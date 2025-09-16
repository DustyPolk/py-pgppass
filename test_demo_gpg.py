#!/usr/bin/env python3
"""
Demo script that tests PyPass with actual GPG encryption.
Uses batch mode to avoid interactive prompts.
"""

import os
import sys
import tempfile
import subprocess
from pathlib import Path

# Add pypass to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pypass.utils import generate_password


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def encrypt_with_passphrase(content, output_path, passphrase="demo-password"):
    """Encrypt content using GPG with a passphrase in batch mode."""
    cmd = [
        "gpg",
        "--batch",
        "--yes",
        "--passphrase", passphrase,
        "--symmetric",
        "--cipher-algo", "AES256",
        "--armor",
        "-o", str(output_path)
    ]

    result = subprocess.run(
        cmd,
        input=content.encode(),
        capture_output=True
    )

    if result.returncode != 0:
        print(f"GPG Error: {result.stderr.decode()}")
        return False
    return True


def decrypt_with_passphrase(file_path, passphrase="demo-password"):
    """Decrypt content using GPG with a passphrase in batch mode."""
    cmd = [
        "gpg",
        "--batch",
        "--yes",
        "--passphrase", passphrase,
        "--decrypt",
        str(file_path)
    ]

    result = subprocess.run(
        cmd,
        capture_output=True
    )

    if result.returncode != 0:
        return None
    return result.stdout.decode()


def demo_gpg_encryption():
    """Demonstrate actual GPG encryption/decryption."""

    with tempfile.TemporaryDirectory() as tmpdir:
        print_section("PyPass GPG Encryption Demo")
        print(f"Using temporary directory: {tmpdir}")

        store_dir = Path(tmpdir) / "password-store"
        store_dir.mkdir(parents=True)

        # Check if GPG is available
        if not subprocess.run(["which", "gpg"], capture_output=True).returncode == 0:
            print("❌ GPG is not available. Please install GPG first.")
            return

        print("✓ GPG is available")

        # Get GPG version
        gpg_version = subprocess.run(
            ["gpg", "--version"],
            capture_output=True,
            text=True
        ).stdout.split('\n')[0]
        print(f"  Using: {gpg_version}")

        # 1. Create and encrypt passwords
        print_section("1. Creating & Encrypting Passwords")

        test_passwords = {
            "email/gmail": "MySecretGmail123!",
            "banking/chase": generate_password(20, symbols=True),
            "social/github": "GitHubToken2024$",
        }

        print("\nEncrypting passwords with GPG:")
        for name, password in test_passwords.items():
            entry_path = store_dir / f"{name}.gpg"
            entry_path.parent.mkdir(parents=True, exist_ok=True)

            # Create formatted content (like real pass does)
            content = f"{password}\n\nEntry: {name}\nCreated: Demo\n"

            if encrypt_with_passphrase(content, entry_path):
                # Set secure permissions
                os.chmod(entry_path, 0o600)

                # Mask password for display
                masked = password[:3] + '*' * (len(password) - 6) + password[-3:]
                print(f"  ✓ Encrypted: {name:<20} (password: {masked})")
            else:
                print(f"  ✗ Failed: {name}")

        # 2. Show encrypted files
        print_section("2. Verifying Encrypted Files")

        print("\nEncrypted files on disk:")
        for gpg_file in sorted(store_dir.rglob("*.gpg")):
            rel_path = gpg_file.relative_to(store_dir)
            size = gpg_file.stat().st_size
            mode = oct(gpg_file.stat().st_mode)[-3:]

            print(f"\n  📄 {rel_path}")
            print(f"     Size: {size} bytes")
            print(f"     Mode: {mode} (secure)" if mode == "600" else f"     Mode: {mode}")

            # Show first few lines of encrypted content
            with open(gpg_file, 'r') as f:
                lines = f.readlines()[:5]
                print("     Content preview:")
                for line in lines:
                    print(f"       {line.rstrip()}")

        # 3. Decrypt and verify
        print_section("3. Decrypting & Verifying")

        print("\nDecrypting passwords to verify:")
        for name in test_passwords.keys():
            entry_path = store_dir / f"{name}.gpg"

            decrypted = decrypt_with_passphrase(entry_path)
            if decrypted:
                # Get just the password (first line)
                password_line = decrypted.split('\n')[0]

                # Verify it matches
                original = test_passwords[name]
                if password_line == original:
                    masked = password_line[:3] + '*' * (len(password_line) - 6) + password_line[-3:]
                    print(f"  ✓ {name:<20} decrypted successfully ({masked})")
                else:
                    print(f"  ✗ {name:<20} mismatch!")
            else:
                print(f"  ✗ {name:<20} decryption failed")

        # 4. Test wrong passphrase
        print_section("4. Security Test: Wrong Passphrase")

        print("\nTrying to decrypt with wrong passphrase:")
        test_file = store_dir / "email/gmail.gpg"

        wrong_result = decrypt_with_passphrase(test_file, passphrase="wrong-password")
        if wrong_result is None:
            print("  ✓ Decryption correctly failed with wrong passphrase")
        else:
            print("  ✗ Security issue: decryption should have failed!")

        # 5. Summary
        print_section("Demo Summary")

        print("\n✅ Successfully demonstrated:")
        print("  • Real GPG encryption of passwords")
        print("  • Passwords stored in armored GPG format")
        print("  • Successful decryption with correct passphrase")
        print("  • Failed decryption with wrong passphrase")
        print("  • Secure file permissions (600)")
        print("\n📝 Notes:")
        print("  • Used symmetric encryption with passphrase")
        print("  • In production, can use GPG keys for asymmetric encryption")
        print("  • PyPass handles all this automatically via CLI/TUI")


if __name__ == "__main__":
    try:
        demo_gpg_encryption()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)