
# SSH Key Manager

🚀 A one-stop tool for SSH key generation, deployment, and management!

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

## Why This Tool?

😫 **Pain Points:**
- Searching for `ssh-keygen` parameters every time you set up a new server
- Managing 27 `id_rsa` files for 100 servers, not knowing which is which
- Company requires key rotation every 90 days, but it's too much hassle
- Forgetting to backup keys before Mac reinstall, locked out of 100+ servers

✨ **This Tool Solves:**
- ✅ One-click SSH key generation - no more remembering parameters
- ✅ Batch key management with notes and tags
- ✅ One-click deployment to remote servers
- ✅ Encrypted backups - never lose keys again
- ✅ Key rotation - easily meet security requirements

## Quick Start

### Install Dependencies

```bash
pip install click cryptography
```

### Usage

```bash
# Generate a new key
python scripts/ssh-key-manager.py generate --name my-server --comment "My production server" --tags production

# List all keys
python scripts/ssh-key-manager.py list

# Deploy key to remote server
python scripts/ssh-key-manager.py deploy --name my-server --host user@example.com

# Backup key (encrypted)
python scripts/ssh-key-manager.py backup --name my-server

# Restore from backup
python scripts/ssh-key-manager.py restore --file my-server-20260318-120000.enc
```

## Features

| Feature | Description |
|---------|-------------|
| **Key Generation** | Supports Ed25519 (recommended) and RSA, one-click generation |
| **Batch Management** | Key notes and tags, easily manage dozens/hundreds of keys |
| **One-click Deploy** | Wraps `ssh-copy-id`, one-click deployment to remote servers |
| **Encrypted Backup** | Fernet encrypted backups, secure and reliable |
| **Key Rotation** | (Planned) Secure key rotation workflow |
| **Multi-device Sync** | (Planned) Key sync across multiple devices |

## Command Reference

### `generate` - Generate Key

```bash
python scripts/ssh-key-manager.py generate \
  --name my-server \
  --comment "Production server" \
  --tags production --tags vps
```

### `list` - List Keys

```bash
python scripts/ssh-key-manager.py list
python scripts/ssh-key-manager.py list --tags production
```

### `deploy` - Deploy Key

```bash
python scripts/ssh-key-manager.py deploy --name my-server --host user@example.com --port 22
```

### `edit` - Edit Key Info

```bash
python scripts/ssh-key-manager.py edit --name my-server --comment "Updated comment" --add-tag important
```

### `backup` - Backup Key

```bash
python scripts/ssh-key-manager.py backup --name my-server --output ~/backups/
```

### `restore` - Restore Key

```bash
python scripts/ssh-key-manager.py restore --file ~/backups/my-server-20260318-120000.enc --force
```

## Directory Structure

```
ssh-key-manager/
├── README.md              # This file
├── SKILL.md               # OpenClaw skill documentation
├── _meta.json             # Skill metadata
├── scripts/               # Script directory
│   ├── ssh-key-manager.py # Main program
│   ├── requirements.txt   # Python dependencies
│   ├── key_generator.py   # Key generation module
│   ├── key_deploy.py      # Key deployment module
│   ├── key_rotate.py      # Key rotation module
│   └── key_backup.py      # Key backup module
└── references/            # Reference documentation
    ├── quickstart.md      # Quick start guide
    ├── commands.md        # Complete command reference
    ├── examples.md        # Usage examples
    ├── troubleshooting.md # Troubleshooting
    ├── ssh-best-practices.md # SSH best practices
    └── paramiko-guide.md  # Paramiko usage guide
```

## Tech Stack

- **Python 3.7+** - Primary development language
- **Click** - Command-line interface framework
- **cryptography** - Encryption library (Fernet encryption)
- **OpenSSH** - Underlying uses system ssh-keygen/ssh-copy-id

## FAQ

### Q: Does it support Windows?
A: Currently primarily supports Linux and macOS. Windows should work with WSL in theory.

### Q: Where are keys stored?
A: Key files are stored in `~/.ssh/`, config file at `~/.ssh/key-manager.json`.

### Q: Are backups secure?
A: Uses Fernet (AES-128-CBC + HMAC-SHA256) encryption, password is set by you.

## Contributing

Issues and Pull Requests are welcome!

## Roadmap

- [ ] v0.2.0 - Key rotation feature
- [ ] v0.3.0 - Multi-device sync
- [ ] v0.4.0 - Web UI interface
- [ ] v1.0.0 - Stable release

## License

MIT License - see LICENSE file for details

## Contact

- GitHub: https://github.com/Jiuwan1997/SSH-key-manager
- Issues: https://github.com/Jiuwan1997/SSH-key-manager/issues

---

**If this tool helped you, don't forget to give a Star ⭐**
