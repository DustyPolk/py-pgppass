from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import Header, Footer, Tree, Input, Static, Button, TextArea
from textual.widget import Widget
from textual.reactive import reactive
from textual.message import Message
from textual.binding import Binding
from textual import events
import asyncio

from .store import PasswordStore
from .utils import copy_to_clipboard, generate_password


class PasswordEntry(Static):
    def __init__(self, name: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.name = name
        self.update(f"🔐 {name}")


class SearchBox(Input):
    def __init__(self, *args, **kwargs):
        super().__init__(placeholder="Search entries...", *args, **kwargs)


class PasswordTree(Tree):
    def __init__(self, store: PasswordStore, *args, **kwargs):
        super().__init__("Password Store", *args, **kwargs)
        self.store = store
        self.refresh_entries()

    def refresh_entries(self, filter_text: str = ""):
        self.clear()
        entries = self.store.list_entries()

        if filter_text:
            entries = [e for e in entries if filter_text.lower() in e.lower()]

        tree_dict = {}
        for entry in entries:
            parts = entry.split("/")
            current = tree_dict
            for part in parts:
                if part not in current:
                    current[part] = {}
                current = current[part]

        def add_nodes(parent_node, items_dict, path=""):
            for name, children in sorted(items_dict.items()):
                current_path = f"{path}/{name}" if path else name
                if children:
                    node = parent_node.add(f"📁 {name}", expand=True)
                    node.data = {"type": "folder", "path": current_path}
                    add_nodes(node, children, current_path)
                else:
                    node = parent_node.add(f"🔐 {name}")
                    node.data = {"type": "entry", "path": current_path}

        add_nodes(self.root, tree_dict)
        self.root.expand()


class PreviewPane(ScrollableContainer):
    content = reactive("")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.text_widget = Static("")

    def compose(self) -> ComposeResult:
        yield self.text_widget

    def watch_content(self, content: str) -> None:
        self.text_widget.update(content)


class PasswordStoreApp(App):
    CSS = """
    PasswordTree {
        width: 40%;
        border: solid green;
    }

    PreviewPane {
        width: 60%;
        border: solid blue;
        padding: 1;
    }

    SearchBox {
        dock: top;
        margin: 1;
    }

    #main-container {
        height: 100%;
    }

    Button {
        margin: 0 1;
    }

    #button-bar {
        dock: bottom;
        height: 3;
        padding: 1;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("/", "focus_search", "Search"),
        Binding("n", "new_entry", "New"),
        Binding("g", "generate", "Generate"),
        Binding("e", "edit_entry", "Edit"),
        Binding("d", "delete_entry", "Delete"),
        Binding("c", "copy_password", "Copy"),
        Binding("r", "refresh", "Refresh"),
        Binding("?", "help", "Help"),
    ]

    def __init__(self):
        super().__init__()
        self.store = PasswordStore()
        self.current_entry = None
        self.title = "PyPass - Password Store"

    def compose(self) -> ComposeResult:
        yield Header()
        yield SearchBox(id="search")
        with Horizontal(id="main-container"):
            self.tree = PasswordTree(self.store)
            yield self.tree
            self.preview = PreviewPane()
            yield self.preview
        with Horizontal(id="button-bar"):
            yield Button("New [n]", id="new", variant="primary")
            yield Button("Generate [g]", id="generate", variant="success")
            yield Button("Copy [c]", id="copy", variant="default")
            yield Button("Edit [e]", id="edit", variant="warning")
            yield Button("Delete [d]", id="delete", variant="error")
        yield Footer()

    def on_mount(self) -> None:
        self.tree.focus()

    def on_tree_node_selected(self, event: Tree.NodeSelected) -> None:
        node = event.node
        if node.data and node.data.get("type") == "entry":
            self.current_entry = node.data.get("path")
            self.show_entry_preview()

    def show_entry_preview(self) -> None:
        if not self.current_entry:
            return

        try:
            content = self.store.show(self.current_entry)
            lines = content.strip().split("\n")

            preview_text = f"[bold cyan]Entry:[/bold cyan] {self.current_entry}\n\n"
            preview_text += "[bold green]Password:[/bold green] "
            preview_text += "••••••••\n\n"

            if len(lines) > 1:
                preview_text += "[bold yellow]Additional Info:[/bold yellow]\n"
                preview_text += "\n".join(lines[1:])

            self.preview.content = preview_text
        except Exception as e:
            self.preview.content = f"[red]Error loading entry: {e}[/red]"

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "search":
            self.tree.refresh_entries(event.value)

    def action_focus_search(self) -> None:
        search = self.query_one("#search")
        search.focus()

    def action_copy_password(self) -> None:
        if not self.current_entry:
            self.notify("No entry selected", severity="warning")
            return

        try:
            content = self.store.show(self.current_entry)
            password = content.strip().split("\n")[0]
            if copy_to_clipboard(password):
                self.notify("Password copied to clipboard (45s timeout)", severity="success")
            else:
                self.notify("Failed to copy to clipboard", severity="error")
        except Exception as e:
            self.notify(f"Error: {e}", severity="error")

    def action_new_entry(self) -> None:
        self.push_screen("entry_form")

    def action_generate(self) -> None:
        self.push_screen("generate_form")

    def action_edit_entry(self) -> None:
        if not self.current_entry:
            self.notify("No entry selected", severity="warning")
            return
        self.push_screen("edit_form", self.current_entry)

    def action_delete_entry(self) -> None:
        if not self.current_entry:
            self.notify("No entry selected", severity="warning")
            return

        def confirm_delete():
            try:
                self.store.remove(self.current_entry)
                self.notify(f"Deleted: {self.current_entry}", severity="success")
                self.tree.refresh_entries()
                self.current_entry = None
                self.preview.content = ""
            except Exception as e:
                self.notify(f"Error: {e}", severity="error")

        self.push_screen("confirm", f"Delete {self.current_entry}?", confirm_delete)

    def action_refresh(self) -> None:
        self.tree.refresh_entries()
        self.notify("Entries refreshed", severity="info")

    def action_help(self) -> None:
        help_text = """
[bold cyan]PyPass Keyboard Shortcuts[/bold cyan]

[bold]Navigation:[/bold]
  j/↓     Move down
  k/↑     Move up
  Enter   Select entry
  /       Search entries

[bold]Actions:[/bold]
  n       New entry
  g       Generate password
  e       Edit entry
  d       Delete entry
  c       Copy password
  r       Refresh list

[bold]Other:[/bold]
  ?       Show this help
  q       Quit
        """
        self.push_screen("help", help_text)