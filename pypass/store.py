import os
import subprocess
import shutil
import tempfile
from pathlib import Path
from typing import Optional, List
import stat


class PasswordStore:
    def __init__(self, store_dir: Optional[Path] = None, recipient: Optional[str] = None):
        if store_dir is None:
            xdg_data_home = os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local/share"))
            store_dir = Path(xdg_data_home) / "py-pass"

        self.store_dir = Path(store_dir)
        self.recipient = recipient
        self.config_file = self.store_dir / ".gpg-id"

    def initialize(self, git: bool = False, recipient: Optional[str] = None) -> None:
        self.store_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(self.store_dir, 0o700)

        if recipient:
            self.recipient = recipient

        if self.recipient:
            self.config_file.write_text(self.recipient + "\n")
            os.chmod(self.config_file, 0o600)

        if git:
            self._git_init()

    def _git_init(self) -> None:
        subprocess.run(["git", "init"], cwd=self.store_dir, check=True)
        gitignore_path = self.store_dir / ".gitignore"
        gitignore_path.write_text("*.tmp\n*.swp\n*.bak\n")
        self._git_add_and_commit("Initialize password store")

    def _git_add_and_commit(self, message: str) -> None:
        if not (self.store_dir / ".git").exists():
            return
        subprocess.run(["git", "add", "-A"], cwd=self.store_dir, check=False)
        subprocess.run(["git", "commit", "-m", message], cwd=self.store_dir, check=False)

    def _get_gpg_recipient(self) -> Optional[str]:
        if self.recipient:
            return self.recipient
        if self.config_file.exists():
            return self.config_file.read_text().strip()
        return None

    def _encrypt(self, content: str, output_path: Path) -> None:
        recipient = self._get_gpg_recipient()

        if recipient:
            cmd = ["gpg", "--quiet", "--encrypt", "--armor", "-r", recipient, "-o", str(output_path)]
        else:
            cmd = ["gpg", "--quiet", "--symmetric", "--armor", "-o", str(output_path)]

        result = subprocess.run(cmd, input=content.encode(), check=True)
        os.chmod(output_path, 0o600)

    def _decrypt(self, path: Path) -> str:
        cmd = ["gpg", "--quiet", "--decrypt", str(path)]
        result = subprocess.run(cmd, capture_output=True, check=True)
        return result.stdout.decode()

    def _get_entry_path(self, name: str) -> Path:
        if not name.endswith(".gpg"):
            name += ".gpg"
        return self.store_dir / name

    def insert(self, name: str, content: Optional[str] = None, multiline: bool = False) -> None:
        entry_path = self._get_entry_path(name)
        entry_path.parent.mkdir(parents=True, exist_ok=True)

        if content is None:
            editor = os.environ.get("EDITOR", "vi")
            with tempfile.NamedTemporaryFile(mode="w+", suffix=".txt", delete=False) as tmp:
                tmp_path = Path(tmp.name)
                os.chmod(tmp_path, 0o600)

                if multiline:
                    tmp.write("\n\n")

                tmp.flush()
                subprocess.run([editor, str(tmp_path)], check=True)

                tmp_path = Path(tmp.name)
                content = tmp_path.read_text()

                try:
                    tmp_path.unlink()
                except:
                    pass

        self._encrypt(content, entry_path)
        self._git_add_and_commit(f"Add {name}")

    def show(self, name: str) -> str:
        entry_path = self._get_entry_path(name)
        if not entry_path.exists():
            raise FileNotFoundError(f"Entry '{name}' not found")
        return self._decrypt(entry_path)

    def edit(self, name: str) -> None:
        entry_path = self._get_entry_path(name)
        if not entry_path.exists():
            raise FileNotFoundError(f"Entry '{name}' not found")

        content = self._decrypt(entry_path)
        editor = os.environ.get("EDITOR", "vi")

        with tempfile.NamedTemporaryFile(mode="w+", suffix=".txt", delete=False) as tmp:
            tmp_path = Path(tmp.name)
            os.chmod(tmp_path, 0o600)
            tmp.write(content)
            tmp.flush()

            subprocess.run([editor, str(tmp_path)], check=True)

            new_content = tmp_path.read_text()

            if shutil.which("shred"):
                subprocess.run(["shred", "-vfz", str(tmp_path)], check=False)
            else:
                tmp_path.write_text("\0" * len(new_content))

            try:
                tmp_path.unlink()
            except:
                pass

        if new_content != content:
            self._encrypt(new_content, entry_path)
            self._git_add_and_commit(f"Edit {name}")

    def remove(self, name: str) -> None:
        entry_path = self._get_entry_path(name)
        if not entry_path.exists():
            raise FileNotFoundError(f"Entry '{name}' not found")

        if shutil.which("shred"):
            subprocess.run(["shred", "-vfz", str(entry_path)], check=False)
        else:
            entry_path.write_bytes(b"\0" * entry_path.stat().st_size)

        entry_path.unlink()

        if entry_path.parent != self.store_dir and not any(entry_path.parent.iterdir()):
            entry_path.parent.rmdir()

        self._git_add_and_commit(f"Remove {name}")

    def list_entries(self, path: str = "") -> List[str]:
        search_dir = self.store_dir / path if path else self.store_dir
        if not search_dir.exists():
            return []

        entries = []
        for item in search_dir.rglob("*.gpg"):
            relative_path = item.relative_to(self.store_dir)
            entry_name = str(relative_path)[:-4]
            entries.append(entry_name)

        return sorted(entries)

    def move(self, old_name: str, new_name: str) -> None:
        old_path = self._get_entry_path(old_name)
        new_path = self._get_entry_path(new_name)

        if not old_path.exists():
            raise FileNotFoundError(f"Entry '{old_name}' not found")

        new_path.parent.mkdir(parents=True, exist_ok=True)
        old_path.rename(new_path)

        if old_path.parent != self.store_dir and not any(old_path.parent.iterdir()):
            old_path.parent.rmdir()

        self._git_add_and_commit(f"Move {old_name} to {new_name}")

    def git_status(self) -> str:
        if not (self.store_dir / ".git").exists():
            raise RuntimeError("Git not initialized")
        result = subprocess.run(["git", "status"], cwd=self.store_dir, capture_output=True, text=True)
        return result.stdout

    def git_push(self) -> None:
        if not (self.store_dir / ".git").exists():
            raise RuntimeError("Git not initialized")
        subprocess.run(["git", "push"], cwd=self.store_dir, check=True)

    def git_pull(self) -> None:
        if not (self.store_dir / ".git").exists():
            raise RuntimeError("Git not initialized")
        subprocess.run(["git", "pull"], cwd=self.store_dir, check=True)