Goal

A Linux-only, password-store utility inspired by pass but written in Python with a modern, beautiful CLI UX. Store each secret as an encrypted file (GPG .gpg) in a simple directory tree, support Git-based sync/versioning, provide a polished interactive TUI and single-command CLI tools, and never leave plaintext on disk.

High-level architecture

CLI entrypoint (Typer or Click) exposing non-interactive commands.

Optional interactive TUI built with Textual (or prompt_toolkit) and Rich for styling — provides search, browsing, previews, and one-key copy to clipboard.

Cryptography performed by calling the system gpg binary via subprocess (recommended) for robustness and to reuse existing keys; fallback: symmetric encryption with gpg --symmetric when no recipient key set.

Files stored under $XDG_DATA_HOME/py-pass (default ~/.local/share/py-pass), with a git repo initialized in that folder for versioning.

Minimal dependency list: typer, rich, textual (or prompt_toolkit if preferred), python-dotenv optional, pytest for tests.

Core commands / UX

Non-interactive CLI:

py-pass init [--git] [--recipient <GPG_ID>] — initialize store and optional git repo; set default recipient.

py-pass insert <path> — opens editor (from $EDITOR) to create a secret; encrypts and saves to <store>/<path>.gpg.

py-pass show <path> [--clip] — decrypt to stdout (or to clipboard if --clip); ensure stdout mode is safe.

py-pass edit <path> — decrypt to a secure temp file, open editor, re-encrypt on save; wipe temp securely.

py-pass generate <path> [--len N] [--symbols] — generate a strong password and write into a new secret template.

py-pass rm <path> — delete entry with confirmation.

py-pass ls [path] — tree listing with icons and colors.

py-pass mv <old> <new> — move/rename an entry.

py-pass import / export — support pass compatible import/export.

py-pass git [push|pull|status] — helper wrappers to commit & push (configurable remote).

Interactive TUI:

Fast fuzzy search (incremental) across entry names.

Preview pane: show first line (password), and optionally decrypted body if user presses a confirm key.

One-key copy to clipboard (with timeout clear).

Dark-mode friendly color scheme, minimalistic, monospace fonts, nice spacing and icons (Unicode).

Keyboard-first: j/k to move, enter to reveal/edit, / to search, g to git menu, q to quit.

Security / safe defaults

Default file permissions 0600 for store files and config.

Prefer calling gpg subprocess to avoid re-implementing crypto.

Do not write decrypted content to persistent disk; when a temp file is required (for editing), create it in tmpfs (if available) or set mode to 0600 and securely wipe (overwrite with zeros) after use.

Use shred where available before unlinking; document limitations of wiping on journaling filesystems/SSDs.

Minimize logging; never log secrets. If we must log commands, redact paths that correspond to secrets.

Clipboard handling: use wl-copy/xclip/xsel; provide a --clip-timeout to clear clipboard automatically after N seconds.

Memory hygiene: zero out bytearrays used for secrets where possible (best-effort).

Data layout