import pytest
from unittest.mock import patch, MagicMock
import subprocess

from pypass.utils import generate_password, copy_to_clipboard, clear_clipboard, format_tree


def test_generate_password_length():
    password = generate_password(length=20)
    assert len(password) == 20

    password = generate_password(length=50)
    assert len(password) == 50


def test_generate_password_with_symbols():
    password = generate_password(length=100, symbols=True)
    has_symbol = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
    assert has_symbol


def test_generate_password_without_symbols():
    password = generate_password(length=100, symbols=False)
    has_symbol = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
    assert not has_symbol


def test_generate_password_randomness():
    passwords = [generate_password(length=20) for _ in range(10)]
    assert len(set(passwords)) == 10


@patch("subprocess.run")
def test_copy_to_clipboard_wl_copy(mock_run):
    mock_run.return_value = MagicMock(returncode=0)

    result = copy_to_clipboard("test_password", timeout=0)
    assert result is True
    mock_run.assert_called_once()
    call_args = mock_run.call_args[0][0]
    assert call_args == ["wl-copy"]


@patch("subprocess.run")
def test_copy_to_clipboard_xclip(mock_run):
    mock_run.side_effect = [
        subprocess.CalledProcessError(1, "wl-copy"),
        MagicMock(returncode=0)
    ]

    result = copy_to_clipboard("test_password", timeout=0)
    assert result is True
    assert mock_run.call_count == 2
    second_call_args = mock_run.call_args_list[1][0][0]
    assert "xclip" in second_call_args


@patch("subprocess.run")
def test_copy_to_clipboard_all_fail(mock_run):
    mock_run.side_effect = subprocess.CalledProcessError(1, "cmd")

    result = copy_to_clipboard("test_password", timeout=0)
    assert result is False


@patch("subprocess.run")
def test_clear_clipboard(mock_run):
    mock_run.return_value = MagicMock(returncode=0)

    clear_clipboard()
    mock_run.assert_called_once()


def test_format_tree():
    entries = [
        "passwords/email",
        "passwords/github",
        "work/vpn",
        "work/ssh",
        "personal/bank"
    ]

    result = format_tree(entries)

    assert "Password Store" in result
    assert "passwords" in result
    assert "work" in result
    assert "personal" in result
    assert "email" in result
    assert "github" in result


def test_format_tree_empty():
    result = format_tree([])
    assert "Password Store" in result


def test_format_tree_single_entry():
    result = format_tree(["single"])
    assert "Password Store" in result
    assert "single" in result


def test_format_tree_nested():
    entries = [
        "a/b/c/d/e",
        "a/b/c/f",
        "a/g"
    ]

    result = format_tree(entries)
    assert "Password Store" in result
    assert "a" in result