import pytest
import tempfile
import shutil
from pathlib import Path
import subprocess
from unittest.mock import patch, MagicMock

from pypass.store import PasswordStore


@pytest.fixture
def temp_store():
    with tempfile.TemporaryDirectory() as tmpdir:
        store = PasswordStore(store_dir=Path(tmpdir))
        yield store


@pytest.fixture
def initialized_store(temp_store):
    temp_store.initialize()
    return temp_store


def test_initialize_creates_directory(temp_store):
    temp_store.initialize()
    assert temp_store.store_dir.exists()
    assert temp_store.store_dir.is_dir()


def test_initialize_with_git(temp_store):
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        temp_store.initialize(git=True)

        git_calls = [call for call in mock_run.call_args_list if "git" in str(call)]
        assert len(git_calls) >= 1


def test_initialize_with_recipient(temp_store):
    recipient = "test@example.com"
    temp_store.initialize(recipient=recipient)

    assert temp_store.config_file.exists()
    assert temp_store.config_file.read_text().strip() == recipient


def test_insert_and_show(initialized_store):
    with patch.object(initialized_store, "_encrypt") as mock_encrypt:
        with patch.object(initialized_store, "_decrypt") as mock_decrypt:
            mock_decrypt.return_value = "test_password"

            # Create the entry file so show() can find it
            entry_path = initialized_store._get_entry_path("test/entry")
            entry_path.parent.mkdir(parents=True, exist_ok=True)
            entry_path.write_text("encrypted_content")

            initialized_store.insert("test/entry", "test_password")
            mock_encrypt.assert_called_once()

            result = initialized_store.show("test/entry")
            assert result == "test_password"


def test_list_entries(initialized_store):
    # Create actual files in the temp directory
    (initialized_store.store_dir / "passwords").mkdir(parents=True, exist_ok=True)
    (initialized_store.store_dir / "work").mkdir(parents=True, exist_ok=True)

    (initialized_store.store_dir / "passwords/email.gpg").write_text("encrypted")
    (initialized_store.store_dir / "passwords/github.gpg").write_text("encrypted")
    (initialized_store.store_dir / "work/vpn.gpg").write_text("encrypted")

    entries = initialized_store.list_entries()
    assert len(entries) == 3
    assert "passwords/email" in entries
    assert "passwords/github" in entries
    assert "work/vpn" in entries


def test_remove_entry(initialized_store):
    entry_path = initialized_store._get_entry_path("test/entry")
    entry_path.parent.mkdir(parents=True, exist_ok=True)
    entry_path.write_text("encrypted_content")

    with patch("subprocess.run"):
        initialized_store.remove("test/entry")

    assert not entry_path.exists()


def test_move_entry(initialized_store):
    old_path = initialized_store._get_entry_path("old/entry")
    old_path.parent.mkdir(parents=True, exist_ok=True)
    old_path.write_text("encrypted_content")

    with patch.object(initialized_store, "_git_add_and_commit"):
        initialized_store.move("old/entry", "new/entry")

    new_path = initialized_store._get_entry_path("new/entry")
    assert new_path.exists()
    assert not old_path.exists()


def test_edit_entry(initialized_store):
    entry_path = initialized_store._get_entry_path("test/entry")
    entry_path.parent.mkdir(parents=True, exist_ok=True)
    entry_path.write_text("encrypted")

    with patch.object(initialized_store, "_decrypt") as mock_decrypt:
        with patch.object(initialized_store, "_encrypt") as mock_encrypt:
            with patch("subprocess.run") as mock_run:
                with tempfile.NamedTemporaryFile(mode="w+", delete=False) as tmp:
                    tmp_path = Path(tmp.name)
                    tmp.write("new_password")
                    tmp.flush()

                    with patch("tempfile.NamedTemporaryFile") as mock_tmpfile:
                        mock_tmpfile.return_value.__enter__.return_value = tmp
                        with patch.object(Path, "read_text") as mock_read:
                            mock_decrypt.return_value = "old_password"
                            mock_read.return_value = "new_password"
                            mock_run.return_value = MagicMock(returncode=0)

                            initialized_store.edit("test/entry")
                            mock_encrypt.assert_called()

                    # Clean up
                    try:
                        tmp_path.unlink()
                    except:
                        pass


def test_git_operations(initialized_store):
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0, stdout="git status output")

        (initialized_store.store_dir / ".git").mkdir()

        status = initialized_store.git_status()
        assert "git" in str(mock_run.call_args_list[-1])

        initialized_store.git_push()
        assert "push" in str(mock_run.call_args_list[-1])

        initialized_store.git_pull()
        assert "pull" in str(mock_run.call_args_list[-1])


def test_entry_not_found(initialized_store):
    with pytest.raises(FileNotFoundError):
        initialized_store.show("nonexistent/entry")

    with pytest.raises(FileNotFoundError):
        initialized_store.edit("nonexistent/entry")

    with pytest.raises(FileNotFoundError):
        initialized_store.remove("nonexistent/entry")