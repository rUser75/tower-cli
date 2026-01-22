# Multilanguage README Pattern
[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/rUser75/tower-cli/blob/main/docs/en/README.md)
[![it](https://img.shields.io/badge/lang-it-green.svg)](https://github.com/rUser75/tower-cli/blob/main/docs/it/README.md)

# Tower CLI - AAP 2.6+ Support

A modified version of `ansible-tower-cli` with support for **Ansible Automation Platform (AAP) 2.6+** including gateway support, mesh topology, and enhanced instance management.

[![it](https://img.shields.io/badge/lang-it-green.svg)](https://github.com/rUser75/tower-cli/blob/main/docs/it/README.md)

---

A modified version of `ansible-tower-cli` with support for **Ansible Automation Platform (AAP) 2.6+** including gateway support, mesh topology, and enhanced instance management.

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/rUser75/tower-cli/blob/main/docs/en/README.md)

---

## Key Features

- ✅ **AAP 2.6 Support** - Auto-detects `/api/controller/v2/` vs `/api/v2/`
- ✅ **Gateway Support** - Manage hop nodes and mesh topology
- ✅ **Enhanced Instance Management** - New fields: node_type, node_state, cpu, memory
- ✅ **New Commands** - `instance health`, `instance jobs`, `gateway list`
- ✅ **Backward Compatible** - Works with Tower 3.x, AWX, and AAP 2.x

## Quick Start

```bash
# Install
pip install --upgrade .

# Configure
tower-cli config host https://your-aap-host
tower-cli config oauth_token YOUR_TOKEN

# List instances
tower-cli instance list

# Check health
tower-cli instance health --id 1
```

## Documentation

### English Documentation 🇬🇧

- [**README.md**](docs/en/README.md) - Main documentation
- [**QUICK_START.md**](docs/en/QUICK_START.md) - Quick start guide
- [**AAP_2.6_SUPPORT.md**](docs/en/AAP_2.6_SUPPORT.md) - AAP 2.6 architecture and features
- [**GATEWAY_SUPPORT.md**](docs/en/GATEWAY_SUPPORT.md) - Gateway and mesh topology guide
- [**DEVELOPMENT_GUIDE.md**](docs/en/DEVELOPMENT_GUIDE.md) - Development guide
- [**CHANGELOG_3.3.10.md**](docs/en/CHANGELOG_3.3.10.md) - Version 3.3.10 changelog

### Italian Documentation 🇮🇹

- [**README.md**](docs/it/README.md) - Documentazione principale
- [**QUICK_START.md**](docs/it/QUICK_START.md) - Guida rapida
- [**AAP_2.6_SUPPORT.md**](docs/it/AAP_2.6_SUPPORT.md) - Architettura e funzionalità AAP 2.6
- [**GATEWAY_SUPPORT.md**](docs/it/GATEWAY_SUPPORT.md) - Guida gateway e mesh topology
- [**DEVELOPMENT_GUIDE.md**](docs/it/DEVELOPMENT_GUIDE.md) - Guida sviluppo
- [**CHANGELOG_3.3.10.md**](docs/it/CHANGELOG_3.3.10.md) - Changelog versione 3.3.10

## Version Information

- **Version**: 3.3.11
- **Compatibility**: AAP 2.6+, Tower 3.6+, AWX 9.0+
- **Python**: 3.6+
- **License**: Apache 2.0

## Author

**rUser75**

## Project Repository

https://github.com/rUser75/tower-cli

## Original Project

This is a modified version of the original ansible-tower-cli project:
https://github.com/ansible/tower-cli

## License

Apache License 2.0 - See LICENSE file for details

---

**⭐ If you find this project useful, please give it a star!**
