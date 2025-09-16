import string
import secrets
import subprocess
import time
import threading
from typing import Optional


def generate_password(length: int = 20, symbols: bool = True) -> str:
    characters = string.ascii_letters + string.digits
    if symbols:
        characters += string.punctuation

    password = "".join(secrets.choice(characters) for _ in range(length))
    return password


def copy_to_clipboard(text: str, timeout: int = 45) -> bool:
    clipboard_commands = [
        ["wl-copy"],
        ["xclip", "-selection", "clipboard"],
        ["xsel", "--clipboard", "--input"],
        ["pbcopy"],
    ]

    for cmd in clipboard_commands:
        try:
            subprocess.run(cmd, input=text.encode(), check=True)
            if timeout > 0:
                threading.Timer(timeout, clear_clipboard).start()
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue

    return False


def clear_clipboard() -> None:
    clipboard_commands = [
        ["wl-copy", "--clear"],
        ["xclip", "-selection", "clipboard"],
        ["xsel", "--clipboard", "--clear"],
    ]

    for cmd in clipboard_commands:
        try:
            if "xclip" in cmd:
                subprocess.run(cmd, input=b"", check=False)
            else:
                subprocess.run(cmd, check=False)
            break
        except FileNotFoundError:
            continue


def format_tree(entries: list, current_path: str = "") -> str:
    from rich.tree import Tree
    from rich.console import Console
    from io import StringIO

    tree_dict = {}
    for entry in entries:
        parts = entry.split("/")
        current = tree_dict
        for part in parts:
            if part not in current:
                current[part] = {}
            current = current[part]

    def build_tree(node, name="Password Store"):
        tree = Tree(f"[bold cyan]{name}[/bold cyan]")
        items = sorted(node.items())
        for key, value in items:
            if value:
                subtree = build_tree(value, key)
                tree.add(subtree)
            else:
                tree.add(f"[green]{key}[/green]")
        return tree

    tree = build_tree(tree_dict)
    console = Console(file=StringIO(), force_terminal=True)
    console.print(tree)
    return console.file.getvalue()