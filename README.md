# PyPass - Modern Password Store

A secure, GPG-encrypted password manager for Linux with a beautiful CLI and TUI interface. Store each password as an encrypted file in a simple directory tree with Git-based sync support.

## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [GPG Setup](#gpg-setup)
- [Quick Start](#quick-start)
- [Command Reference](#command-reference)
- [Interactive TUI](#interactive-tui)
- [Examples](#examples)
- [Security](#security)
- [Troubleshooting](#troubleshooting)

## Features

- 🔐 **GPG Encryption**: Military-grade encryption using system GPG
- 📁 **Simple Storage**: Organized directory tree structure
- 🎨 **Beautiful TUI**: Interactive terminal interface with search
- 📋 **Clipboard Support**: Auto-clearing clipboard (45 seconds)
- 🔑 **Password Generation**: Secure random password generator
- 📚 **Git Integration**: Version control and syncing
- 🔒 **Secure**: File permissions, memory wiping, shred support

## Installation

### Prerequisites

```bash
# Install GPG (if not already installed)
sudo apt-get install gnupg    # Debian/Ubuntu
sudo dnf install gnupg2        # Fedora
sudo pacman -S gnupg           # Arch
brew install gnupg             # macOS

# Install Python 3.8+
python3 --version

# Clone the repository
git clone https://github.com/yourusername/pypass.git
cd pypass

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install PyPass
pip install -e .
```

## GPG Setup

### Option 1: Using Symmetric Encryption (Passphrase Only)

This is the simplest option - uses a passphrase to encrypt/decrypt passwords.

```bash
# Initialize password store with symmetric encryption
py-pass init

# You'll be prompted for a passphrase when adding/viewing passwords
# GPG will remember your passphrase for a session
```

### Option 2: Create a GPG Key Pair (Recommended)

More secure and convenient - uses public/private key encryption.

```bash
# 1. Generate a new GPG key pair
gpg --full-generate-key

# Follow prompts:
# - Select: (1) RSA and RSA
# - Key size: 4096
# - Expiration: 0 (no expiration) or your preference
# - Real name: Your Name
# - Email: your.email@example.com
# - Comment: PyPass Password Store (optional)
# - Passphrase: [strong passphrase to protect your key]

# 2. List your keys to find your key ID
gpg --list-secret-keys --keyid-format LONG

# Output example:
# sec   rsa4096/ABCD1234EFGH5678 2024-01-01 [SC]
#       Key fingerprint = 1234 5678 90AB CDEF ...
# uid                 [ultimate] Your Name <your.email@example.com>

# 3. Initialize PyPass with your GPG key
py-pass init --recipient your.email@example.com

# Or use the key ID
py-pass init --recipient ABCD1234EFGH5678
```

### Configure GPG Agent (Optional but Recommended)

Make GPG remember your passphrase for a session:

```bash
# Edit GPG agent config
echo "default-cache-ttl 3600" >> ~/.gnupg/gpg-agent.conf
echo "max-cache-ttl 86400" >> ~/.gnupg/gpg-agent.conf

# Reload GPG agent
gpgconf --reload gpg-agent

# For WSL users, add to ~/.bashrc:
export GPG_TTY=$(tty)
```

## Quick Start

```bash
# Initialize password store with Git support
py-pass init --git --recipient your.email@example.com

# Add your first password
py-pass insert email/gmail
# Enter password when prompted

# Generate a secure password
py-pass generate github --length 25 --symbols

# View a password
py-pass show github

# Copy to clipboard (clears after 45 seconds)
py-pass show github --clip

# Launch interactive TUI
py-pass tui
```

## Command Reference

### Initialize Store

```bash
# Basic initialization (symmetric encryption)
py-pass init

# With GPG recipient
py-pass init --recipient user@example.com

# With Git repository
py-pass init --git

# Full setup
py-pass init --git --recipient user@example.com
```

### Insert Passwords

```bash
# Add a simple password (prompted)
py-pass insert email/gmail
Password: ********
Password (confirm): ********

# Add with multiline content (opens editor)
py-pass insert --multiline email/gmail

# Add password with metadata (in editor)
py-pass insert website/amazon
# Editor opens, add:
# MyPassword123!
# Username: john@example.com
# URL: https://amazon.com
# Notes: Prime account
```

### Generate Passwords

```bash
# Generate with defaults (20 chars, with symbols)
py-pass generate social/twitter

# Custom length
py-pass generate social/facebook --length 30

# Without symbols (alphanumeric only)
py-pass generate work/vpn --length 25 --no-symbols

# Multiple passwords at once
for site in github gitlab bitbucket; do
    py-pass generate dev/$site --length 24
done
```

### Show/Copy Passwords

```bash
# Display password and metadata
py-pass show email/gmail

# Copy password to clipboard (auto-clears in 45s)
py-pass show email/gmail --clip

# Show all passwords in a category
py-pass ls email

# Show entire password tree
py-pass ls
```

### Edit Existing Passwords

```bash
# Edit password (opens in $EDITOR)
py-pass edit email/gmail

# The editor will open with current content
# Make changes and save
```

### Move/Rename Entries

```bash
# Rename a password
py-pass mv email/oldgmail email/gmail

# Move to different category
py-pass mv social/twitter social-media/twitter

# Reorganize structure
py-pass mv work/ssh/prod work/production/ssh
```

### Delete Passwords

```bash
# Delete with confirmation prompt
py-pass rm email/old-account

# Force delete (no prompt)
py-pass rm --force temp/test-password
```

### List/Search Passwords

```bash
# List all passwords (tree view)
py-pass ls

# List specific directory
py-pass ls work

# List with pattern (in TUI, press / to search)
py-pass ls | grep -i email
```

### Git Operations

```bash
# Check status
py-pass git status

# Push to remote
py-pass git push

# Pull from remote
py-pass git pull

# Set up remote (do this after init --git)
cd ~/.local/share/py-pass
git remote add origin git@github.com:yourusername/passwords.git
git push -u origin main
```

## Interactive TUI

Launch the interactive terminal UI:

```bash
py-pass tui
```

### TUI Keyboard Shortcuts

| Key | Action | Description |
|-----|--------|-------------|
| `/` | Search | Filter password entries |
| `j`/`↓` | Down | Navigate down |
| `k`/`↑` | Up | Navigate up |
| `Enter` | Select | View password details |
| `n` | New | Create new password |
| `g` | Generate | Generate new password |
| `e` | Edit | Edit selected password |
| `d` | Delete | Delete selected password |
| `c` | Copy | Copy password to clipboard |
| `r` | Refresh | Refresh password list |
| `?` | Help | Show help screen |
| `q` | Quit | Exit TUI |

## Examples

### Complete Workflow Example

```bash
# 1. Set up GPG key
gpg --full-generate-key
# Follow prompts...

# 2. Initialize password store
py-pass init --git --recipient your.email@example.com

# 3. Add various passwords
py-pass generate email/gmail --length 20
py-pass generate email/work --length 20
py-pass insert social/twitter
py-pass generate banking/chase --length 30 --symbols
py-pass generate cloud/aws --length 25

# 4. Organize passwords
py-pass mv email/work work/email
py-pass mv cloud/aws work/aws

# 5. Set up Git remote
cd ~/.local/share/py-pass
git remote add origin git@github.com:yourusername/passwords.git
git push -u origin main

# 6. Use passwords
py-pass show work/email --clip
py-pass ls work
py-pass tui  # Browse interactively
```

### Import from Another Password Manager

```bash
# Example: Import from a CSV file
cat passwords.csv | while IFS=, read -r name username password; do
    echo -e "$password\nUsername: $username" | py-pass insert "$name"
done
```

### Backup and Restore

```bash
# Backup (the store is just a directory!)
tar -czf passwords-backup.tar.gz ~/.local/share/py-pass

# Restore
tar -xzf passwords-backup.tar.gz -C ~/

# Or use Git
cd ~/.local/share/py-pass
git push  # Backup
git pull  # Restore/sync
```

### Team Sharing (Multiple Recipients)

```bash
# Initialize with multiple GPG recipients
py-pass init --recipient alice@team.com

# Add another team member
echo "bob@team.com" >> ~/.local/share/py-pass/.gpg-id

# Re-encrypt all passwords for new recipient
cd ~/.local/share/py-pass
find . -name "*.gpg" -exec py-pass edit {} \;
```

### Advanced Usage

```bash
# Bulk generate passwords for migration
for site in $(cat sites.txt); do
    py-pass generate "migration/$site" --length 24
done

# Find old passwords (using Git history)
cd ~/.local/share/py-pass
git log --follow -- "email/gmail.gpg"

# Export password list (without passwords)
py-pass ls | grep -E "^\s+•" | sed 's/.*• //' > password-list.txt

# Check password age
cd ~/.local/share/py-pass
find . -name "*.gpg" -mtime +365 -print  # Passwords older than 1 year
```

## Security

### Security Features

- **GPG Encryption**: Industry-standard encryption (AES-256)
- **File Permissions**: All password files are mode 0600 (owner only)
- **Memory Security**: Passwords cleared from memory after use
- **Clipboard Security**: Auto-clear after 45 seconds
- **Shred Support**: Secure file deletion when available
- **No Temp Files**: No plaintext temporary files created

### Best Practices

1. **Use GPG Keys**: Prefer asymmetric encryption over symmetric
2. **Strong Passphrase**: Protect your GPG key with a strong passphrase
3. **Regular Backups**: Use Git to maintain backups
4. **Unique Passwords**: Generate unique passwords for each service
5. **Regular Updates**: Periodically update old passwords
6. **Secure Machine**: Only use on trusted, encrypted systems

### Security Audit

```bash
# Check file permissions
find ~/.local/share/py-pass -type f -not -perm 600

# Verify encryption
file ~/.local/share/py-pass/email/gmail.gpg
# Should show: PGP message

# Test encryption
echo "test" | gpg --armor --encrypt -r your.email@example.com
```

## Troubleshooting

### GPG Issues

**Problem**: "gpg: problem with the agent: Inappropriate ioctl for device"

```bash
# Solution 1: Set GPG_TTY
export GPG_TTY=$(tty)
echo 'export GPG_TTY=$(tty)' >> ~/.bashrc

# Solution 2: Restart GPG agent
gpgconf --kill gpg-agent
gpgconf --launch gpg-agent
```

**Problem**: "gpg: error creating passphrase: Operation cancelled"

```bash
# Use batch mode for non-interactive
echo "password" | gpg --batch --yes --passphrase-fd 0 --decrypt file.gpg

# Or configure pinentry
sudo apt-get install pinentry-tty  # or pinentry-gtk2
echo "pinentry-program /usr/bin/pinentry-tty" >> ~/.gnupg/gpg-agent.conf
```

### WSL-Specific Issues

```bash
# Add to ~/.bashrc for WSL
export GPG_TTY=$(tty)
export DISPLAY=:0

# For clipboard support in WSL
# Install Windows clipboard tool
```

### Permission Denied

```bash
# Fix permissions
chmod 700 ~/.local/share/py-pass
find ~/.local/share/py-pass -type f -exec chmod 600 {} \;
find ~/.local/share/py-pass -type d -exec chmod 700 {} \;
```

### Git Sync Issues

```bash
# Merge conflicts in encrypted files
# Always pull before making changes
py-pass git pull

# If conflicts occur, resolve manually
cd ~/.local/share/py-pass
git status
git checkout --theirs path/to/file.gpg  # or --ours
git add .
git commit -m "Resolved sync conflict"
```

### Can't Find Passwords

```bash
# Check store location
echo $XDG_DATA_HOME

# Default location
ls ~/.local/share/py-pass

# Check if initialized
cat ~/.local/share/py-pass/.gpg-id
```

## Data Storage

Passwords are stored in: `$XDG_DATA_HOME/py-pass` (default: `~/.local/share/py-pass`)

Structure:
```
~/.local/share/py-pass/
├── .gpg-id           # GPG recipient(s)
├── .git/            # Git repository (if enabled)
├── email/
│   ├── gmail.gpg
│   └── work.gpg
├── banking/
│   └── chase.gpg
└── social/
    ├── twitter.gpg
    └── github.gpg
```

## Contributing

Pull requests welcome! Please ensure:
- All tests pass: `pytest`
- Code is formatted: `black pypass/`
- Linting passes: `ruff check pypass/`

## License

MIT License - see LICENSE file for details.

## Acknowledgments

Inspired by the original [pass](https://www.passwordstore.org/) password manager by Jason A. Donenfeld.