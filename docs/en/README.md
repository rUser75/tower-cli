# Ansible Tower CLI 3.3.10 - Gateway Support

## 🎯 Summary of Changes

This version of `ansible-tower-cli` has been modified to support **gateways (hop nodes)** introduced in Ansible Tower 3.6+ and compatible with **Ansible Automation Platform (AAP) 2.6+**.

## ✅ What Was Done

### Chosen Approach
Instead of creating a new `gateway.py` file, we **extended the existing `instance.py` resource**.

**Why this choice?**
- Gateways are NOT a separate API resource, but a **type of instance** (hop node)
- Maintains backward compatibility with previous Tower versions
- Less code duplication and easier to maintain
- Reflects the actual Ansible Tower architecture

### Modified Files

#### 1. `tower_cli/resources/instance.py`
**Added new fields:**
- `node_type` - execution, hop (gateway), or hybrid
- `node_state` - node state in the mesh
- `listener_port` - receptor port for gateway
- `cpu`, `memory`, `last_seen` - advanced monitoring

**Added new commands:**
- `tower-cli instance health --instance <id>`
- `tower-cli instance jobs --instance <id>`

#### 2. `tower_cli/constants.py`
- Version updated to `3.3.10`

## 🚀 How to Use

### Installation
```bash
cd /myData/git/pythonVENV/ansible-tower-cli-3.3.9
pip install --upgrade .
```

### Main Commands

#### List all instances (including gateways)
```bash
tower-cli instance list
```

#### Filter only gateways
```bash
tower-cli instance list --node-type hop
```

#### View gateway details
```bash
tower-cli instance get --hostname gateway-01
```

#### Verify gateway health
```bash
tower-cli instance health --instance gateway-01
```

#### List jobs on an instance
```bash
tower-cli instance jobs --instance gateway-01
```

#### Configure a node as gateway
```bash
tower-cli instance modify --hostname node-01 --node-type hop
```

## 📊 Node Types

- **execution**: Nodes that execute Ansible jobs
- **hop (gateway)**: Nodes that route traffic but don't execute jobs
- **hybrid**: Nodes that do both

## 🔄 Compatibility

### Works with:
- ✅ Ansible Tower 3.6+
- ✅ AWX 9.0+
- ✅ AAP 2.6+

### Backward Compatibility:
- ✅ Tower < 3.6: new fields are ignored
- ✅ Existing commands work normally
- ✅ No breaking changes

## 📖 Complete Documentation

See the documentation files for more details:

- **`GATEWAY_SUPPORT_EN.md`** - Complete guide with examples and troubleshooting
- **`CHANGELOG_3.3.10_EN.md`** - Technical detail of changes

## 🧪 Testing

To test the changes:

```bash
# Configure connection
tower-cli config host https://your-tower
tower-cli config username admin
tower-cli config password your-password

# Base test
tower-cli instance list

# Test new features (requires Tower 3.6+)
tower-cli instance health --instance 1
tower-cli instance jobs --instance 1
```

## 📝 Important Notes

1. **No gateway.py file**: We evaluated and chose NOT to create a separate file
2. **Extension of instance.py**: Cleaner and architecturally correct approach
3. **Backward compatible**: Works with older Tower versions too
4. **Automatic fallbacks**: If endpoints don't exist, uses alternatives

## 🔧 Structure of Changes

```
tower_cli/
├── resources/
│   └── instance.py          [MODIFIED] Added gateway support
├── constants.py             [MODIFIED] Version 3.3.10
├── GATEWAY_SUPPORT_EN.md    [NEW] Complete documentation
├── CHANGELOG_3.3.10_EN.md   [NEW] Technical changes log
└── README_EN.md             [NEW] This file
```

## 🎓 Complete Example

```bash
# 1. Installation
cd /myData/git/pythonVENV/ansible-tower-cli-3.3.9
pip install --upgrade .

# 2. Configuration
tower-cli config host https://tower.example.com
tower-cli config username admin
tower-cli config password mypassword

# 3. Verify version
tower-cli --version
# Output: Tower CLI 3.3.10

# 4. List all instances
tower-cli instance list

# 5. List only gateways
tower-cli instance list --node-type hop

# 6. Specific gateway details
tower-cli instance get --hostname gateway-dmz

# 7. Gateway health
tower-cli instance health --instance gateway-dmz --format json

# 8. Running jobs
tower-cli instance jobs --instance gateway-dmz
```

## ❓ Frequently Asked Questions

### Q: Why didn't you create gateway.py?
**A:** Because gateways are not a separate API resource in Tower. They are a type of instance with `node_type=hop`. Extending instance.py is the correct approach.

### Q: Does it work with Tower 3.5?
**A:** Yes! New fields are simply ignored. Everything else works normally.

### Q: How do I know if my Tower supports gateways?
**A:** Try `tower-cli instance list`. If you see the `node_type` field, your Tower supports mesh topology.

### Q: Can I create a gateway via CLI?
**A:** No, gateways must be installed and configured at the system level. You can only modify properties of existing instances.

## 🐛 Troubleshooting

### Error: "Field 'node_type' not found"
→ Your Tower doesn't support mesh topology. Fields ignored, everything else works.

### Error: "The requested object could not be found" on health
→ Normal on Tower < 3.6. Automatic fallback is used.

### Gateways don't appear
→ Use `--all-pages`: `tower-cli instance list --all-pages`

## 📞 Support

For issues or questions:
1. See `GATEWAY_SUPPORT_EN.md` for detailed documentation
2. Check `CHANGELOG_3.3.10_EN.md` for technical details
3. Verify Tower version (requires 3.6+ for all features)

---
**Version**: 3.3.10
**Compatibility**: Ansible Tower 3.6+ / AWX 9.0+ / AAP 2.6+
**Date**: 2026-01-21
**Author**: rUser75
**Project**: https://github.com/rUser75/tower-cli
