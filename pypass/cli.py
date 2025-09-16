import typer
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.prompt import Confirm
import sys

from .store import PasswordStore
from .utils import generate_password, copy_to_clipboard, format_tree

app = typer.Typer(help="A modern password store utility")
console = Console()


def get_store() -> PasswordStore:
    return PasswordStore()


@app.command()
def init(
    git: bool = typer.Option(False, "--git", help="Initialize git repository"),
    recipient: Optional[str] = typer.Option(None, "--recipient", "-r", help="GPG recipient ID"),
):
    """Initialize password store"""
    store = get_store()
    try:
        store.initialize(git=git, recipient=recipient)
        console.print("[green]Password store initialized successfully![/green]")
        if git:
            console.print("[cyan]Git repository initialized[/cyan]")
        if recipient:
            console.print(f"[cyan]Default recipient set to: {recipient}[/cyan]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def insert(
    path: str = typer.Argument(..., help="Path for the new password entry"),
    multiline: bool = typer.Option(False, "--multiline", "-m", help="Enable multiline input"),
):
    """Create a new password entry"""
    store = get_store()
    try:
        password = typer.prompt("Password", hide_input=True, confirmation_prompt=True)
        store.insert(path, password)
        console.print(f"[green]Password stored at: {path}[/green]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def show(
    path: str = typer.Argument(..., help="Path to the password entry"),
    clip: bool = typer.Option(False, "--clip", "-c", help="Copy to clipboard"),
):
    """Display a password entry"""
    store = get_store()
    try:
        content = store.show(path)
        if clip:
            lines = content.strip().split("\n")
            password = lines[0] if lines else ""
            if copy_to_clipboard(password):
                console.print(f"[green]Password copied to clipboard (will clear in 45 seconds)[/green]")
            else:
                console.print("[yellow]Could not copy to clipboard, showing password:[/yellow]")
                console.print(password)
        else:
            console.print(content)
    except FileNotFoundError:
        console.print(f"[red]Entry '{path}' not found[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def edit(path: str = typer.Argument(..., help="Path to the password entry")):
    """Edit an existing password entry"""
    store = get_store()
    try:
        store.edit(path)
        console.print(f"[green]Entry '{path}' updated[/green]")
    except FileNotFoundError:
        console.print(f"[red]Entry '{path}' not found[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def generate(
    path: str = typer.Argument(..., help="Path for the new password entry"),
    length: int = typer.Option(20, "--length", "-l", help="Password length"),
    symbols: bool = typer.Option(True, "--symbols/--no-symbols", help="Include symbols"),
):
    """Generate a new password and store it"""
    store = get_store()
    try:
        password = generate_password(length=length, symbols=symbols)

        template = f"{password}\n\nGenerated password\nLength: {length}\nSymbols: {symbols}\n"
        store.insert(path, template)

        console.print(f"[green]Generated password stored at: {path}[/green]")
        if copy_to_clipboard(password):
            console.print("[cyan]Password copied to clipboard (will clear in 45 seconds)[/cyan]")
        else:
            console.print(f"[yellow]Generated password:[/yellow] {password}")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def rm(
    path: str = typer.Argument(..., help="Path to the password entry"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation"),
):
    """Remove a password entry"""
    store = get_store()
    try:
        if not force:
            if not Confirm.ask(f"Remove entry '{path}'?"):
                raise typer.Abort()

        store.remove(path)
        console.print(f"[green]Entry '{path}' removed[/green]")
    except FileNotFoundError:
        console.print(f"[red]Entry '{path}' not found[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def ls(path: Optional[str] = typer.Argument(None, help="Path to list")):
    """List password entries"""
    store = get_store()
    try:
        entries = store.list_entries(path or "")
        if entries:
            output = format_tree(entries)
            console.print(output)
        else:
            console.print("[yellow]No entries found[/yellow]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def mv(
    old_path: str = typer.Argument(..., help="Current path"),
    new_path: str = typer.Argument(..., help="New path"),
):
    """Move or rename a password entry"""
    store = get_store()
    try:
        store.move(old_path, new_path)
        console.print(f"[green]Moved '{old_path}' to '{new_path}'[/green]")
    except FileNotFoundError:
        console.print(f"[red]Entry '{old_path}' not found[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def git(
    action: str = typer.Argument(..., help="Git action: status, push, or pull"),
):
    """Git operations on the password store"""
    store = get_store()
    try:
        if action == "status":
            status = store.git_status()
            console.print(status)
        elif action == "push":
            store.git_push()
            console.print("[green]Changes pushed to remote[/green]")
        elif action == "pull":
            store.git_pull()
            console.print("[green]Changes pulled from remote[/green]")
        else:
            console.print(f"[red]Unknown git action: {action}[/red]")
            console.print("[yellow]Valid actions: status, push, pull[/yellow]")
            raise typer.Exit(1)
    except RuntimeError as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def tui():
    """Launch interactive TUI"""
    from .tui import PasswordStoreApp
    app = PasswordStoreApp()
    app.run()


if __name__ == "__main__":
    app()