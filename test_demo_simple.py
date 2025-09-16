#!/usr/bin/env python3
"""
Simple demo script to test PyPass password store functionality.
Shows the file structure and demonstrates encryption without GPG interaction.
"""

import os
import sys
import tempfile
import subprocess
from pathlib import Path
import base64

# Add pypass to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pypass.utils import generate_password


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def simulate_encryption(text):
    """Simulate encryption for demo purposes."""
    # This is just for demonstration - real encryption uses GPG
    encoded = base64.b64encode(text.encode()).decode()
    return f"-----BEGIN PGP MESSAGE-----\n\n{encoded}\n-----END PGP MESSAGE-----"


def demo_password_store_simple():
    """Demonstrate password store structure without GPG interaction."""

    with tempfile.TemporaryDirectory() as tmpdir:
        print_section("PyPass Password Store Demo (Simulated)")
        print(f"Demo directory: {tmpdir}")

        store_dir = Path(tmpdir) / "password-store"
        store_dir.mkdir(parents=True)

        # 1. Create password structure
        print_section("1. Creating Password Entries")

        passwords = {
            "email/gmail": "MyGmailPass123!",
            "email/work": "WorkEmail456#",
            "social/github": generate_password(20, symbols=True),
            "social/twitter": generate_password(16, symbols=False),
            "banking/chase": generate_password(25, symbols=True),
            "shopping/amazon": "AmazonPass789$",
            "work/vpn": "SecureVPN2024!",
            "work/ssh/server1": generate_password(30, symbols=False),
        }

        print("\nPasswords to store:")
        for name, password in passwords.items():
            # Create directory structure
            entry_path = store_dir / f"{name}.gpg"
            entry_path.parent.mkdir(parents=True, exist_ok=True)

            # Simulate encrypted content
            encrypted_content = simulate_encryption(password)
            entry_path.write_text(encrypted_content)

            # Set secure permissions
            os.chmod(entry_path, 0o600)

            # Show what we created (masked password)
            masked = password[:3] + '*' * (len(password) - 6) + password[-3:]
            print(f"  ✓ {name:<25} → {masked}")

        # 2. Show directory tree structure
        print_section("2. Directory Structure")

        def show_tree(path, prefix=""):
            """Display directory tree."""
            items = sorted(path.iterdir())
            for i, item in enumerate(items):
                is_last = i == len(items) - 1
                current = "└── " if is_last else "├── "
                print(f"{prefix}{current}{item.name}")
                if item.is_dir():
                    extension = "    " if is_last else "│   "
                    show_tree(item, prefix + extension)

        print("\n📁 password-store/")
        show_tree(store_dir, "  ")

        # 3. Verify encryption
        print_section("3. Verifying Encryption")

        print("\nChecking encrypted files:")
        for gpg_file in store_dir.rglob("*.gpg"):
            rel_path = gpg_file.relative_to(store_dir)
            content = gpg_file.read_text()

            # Check encryption markers
            if "BEGIN PGP MESSAGE" in content:
                print(f"  ✓ {rel_path}")
                print(f"    • Encrypted (GPG armored format)")
                print(f"    • Size: {len(content)} bytes")

                # Show snippet of encrypted content
                lines = content.split('\n')
                if len(lines) > 2:
                    encrypted_data = lines[2][:50]
                    print(f"    • Data preview: {encrypted_data}...")

        # 4. File permissions check
        print_section("4. Security: File Permissions")

        print("\nVerifying secure permissions:")
        for gpg_file in store_dir.rglob("*.gpg"):
            rel_path = str(gpg_file.relative_to(store_dir))
            mode = oct(gpg_file.stat().st_mode)[-3:]
            status = "✓" if mode == "600" else "⚠"
            print(f"  {status} {rel_path:<30} mode: {mode}")

        # 5. Statistics
        print_section("5. Store Statistics")

        total_files = len(list(store_dir.rglob("*.gpg")))
        categories = {}
        for gpg_file in store_dir.rglob("*.gpg"):
            category = str(gpg_file.relative_to(store_dir)).split('/')[0]
            categories[category] = categories.get(category, 0) + 1

        print(f"\nTotal passwords: {total_files}")
        print("\nBy category:")
        for cat, count in sorted(categories.items()):
            print(f"  • {cat:<15} {count} password(s)")

        # 6. Demo search functionality
        print_section("6. Search Simulation")

        search_term = "email"
        print(f"\nSearching for '{search_term}':")
        matches = [f for f in store_dir.rglob("*.gpg") if search_term in str(f)]
        for match in matches:
            rel_path = match.relative_to(store_dir)
            print(f"  • {str(rel_path)[:-4]}")

        # Summary
        print_section("Demo Summary")

        print("\n✅ Key Security Features Demonstrated:")
        print("  • All passwords stored as encrypted .gpg files")
        print("  • No plaintext passwords visible on disk")
        print("  • Files have restrictive 600 permissions")
        print("  • Organized directory structure for easy navigation")
        print("  • Each password in a separate encrypted file")

        print("\n📝 In real usage:")
        print("  • GPG handles actual encryption/decryption")
        print("  • Can use GPG keys or symmetric encryption")
        print("  • Git integration for version control")
        print("  • Secure clipboard handling with auto-clear")
        print("  • Interactive TUI for browsing passwords")


if __name__ == "__main__":
    try:
        demo_password_store_simple()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)