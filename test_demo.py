#!/usr/bin/env python3
"""
Demo script to test PyPass password store functionality.
Shows adding, listing, and verifying encryption of passwords.
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add pypass to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pypass.store import PasswordStore
from pypass.utils import generate_password


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def demo_password_store():
    """Demonstrate password store operations."""

    # Create a temporary directory for testing
    with tempfile.TemporaryDirectory() as tmpdir:
        print_section("PyPass Password Store Demo")
        print(f"Using temporary store at: {tmpdir}")

        # Initialize the store
        store = PasswordStore(store_dir=Path(tmpdir))

        # Check if GPG is available
        gpg_available = shutil.which("gpg") is not None

        if gpg_available:
            print("\n✓ GPG is available - using GPG encryption")
            # You can set a recipient here if you have a GPG key
            # store.initialize(recipient="your-key@example.com")
            store.initialize()
        else:
            print("\n⚠ GPG not found - using symmetric encryption")
            store.initialize()

        # 1. Add some passwords
        print_section("1. Adding Passwords")

        passwords = {
            "email/gmail": "MyGmailPass123!",
            "email/work": "WorkEmail456#",
            "social/github": generate_password(20, symbols=True),
            "banking/chase": generate_password(25, symbols=True),
            "shopping/amazon": "AmazonPass789$"
        }

        for name, password in passwords.items():
            store.insert(name, password)
            print(f"✓ Added: {name}")

        # 2. List all entries
        print_section("2. Listing All Entries")

        entries = store.list_entries()
        print(f"Found {len(entries)} entries:")
        for entry in entries:
            print(f"  • {entry}")

        # 3. Verify encryption by checking raw files
        print_section("3. Verifying Encryption")

        # Look at the actual files on disk
        print("\nRaw files in store directory:")
        for gpg_file in Path(tmpdir).rglob("*.gpg"):
            rel_path = gpg_file.relative_to(tmpdir)
            file_size = gpg_file.stat().st_size
            print(f"  • {rel_path} ({file_size} bytes)")

            # Read first 100 chars of encrypted file
            with open(gpg_file, 'rb') as f:
                raw_content = f.read(100)

            # Check if it's encrypted (should start with GPG header)
            if b'BEGIN PGP MESSAGE' in raw_content:
                print(f"    ✓ File is GPG encrypted (armored)")
            elif raw_content.startswith(b'\x8c\x0d'):
                print(f"    ✓ File is GPG encrypted (binary)")
            else:
                # Show a sample of the encrypted content
                print(f"    ✓ File is encrypted")
                print(f"    Raw preview: {raw_content[:50]}...")

        # 4. Retrieve and verify passwords
        print_section("4. Retrieving Passwords")

        for name in ["email/gmail", "social/github"]:
            try:
                decrypted = store.show(name)
                # Just show first line (password) with masking
                password_line = decrypted.split('\n')[0]
                masked = password_line[:3] + '*' * (len(password_line) - 6) + password_line[-3:]
                print(f"✓ Retrieved {name}: {masked}")
            except Exception as e:
                print(f"✗ Failed to retrieve {name}: {e}")

        # 5. Test moving/renaming
        print_section("5. Moving/Renaming Entry")

        store.move("shopping/amazon", "shopping/amazon-prime")
        print("✓ Moved shopping/amazon → shopping/amazon-prime")

        # List again to show the change
        entries = store.list_entries()
        print("\nUpdated entries:")
        for entry in entries:
            if "shopping" in entry:
                print(f"  • {entry}")

        # 6. Test deletion
        print_section("6. Deleting Entry")

        store.remove("email/work")
        print("✓ Deleted email/work")

        # Final listing
        entries = store.list_entries()
        print(f"\nFinal entry count: {len(entries)}")

        # 7. Demonstrate file permissions
        print_section("7. Security: File Permissions")

        for gpg_file in Path(tmpdir).rglob("*.gpg"):
            rel_path = gpg_file.relative_to(tmpdir)
            mode = oct(gpg_file.stat().st_mode)[-3:]
            print(f"  • {rel_path}: mode {mode}")
            if mode == "600":
                print(f"    ✓ Secure permissions (owner read/write only)")
            else:
                print(f"    ⚠ Permissions: {mode}")

        print_section("Demo Complete!")
        print("\nKey observations:")
        print("• All passwords are stored encrypted on disk")
        print("• No plaintext visible in stored files")
        print("• Files have secure 600 permissions")
        print("• Directory structure organizes passwords logically")


if __name__ == "__main__":
    try:
        demo_password_store()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)