# Tower CLI 3.3.11 - AAP 2.6 Support

## 🎯 Summary of Changes

This version of `ansible-tower-cli` (v3.3.11) adds complete support for **Ansible Automation Platform (AAP) 2.6** with:

1. **API Auto-Detection** - Automatically detects if using `/api/v2/` (legacy) or `/api/controller/v2/` (AAP 2.x)
2. **Extended Instance Resource** - Complete support for control, execution and hop nodes with new commands
3. **Gateway Resource** - New resource for managing Gateway Service Nodes of AAP 2.6

---

## 🏗️ AAP 2.6 Architecture

AAP 2.6 introduces a **new API architecture** with two separate components:

### 1. **Controller API** (`/api/controller/v2/`)
Manages the automation controller (formerly Ansible Tower):
- Instances (control, execution, hop nodes)
- Instance Groups
- Jobs, Job Templates
- Inventories, Projects
- Credentials, Organizations
- Workflows

### 2. **Gateway API** (`/api/gateway/v1/`)
Manages the gateway service (new in AAP 2.x):
- Service Nodes - Gateway nodes
- Service Clusters - Service clusters
- Services - Registered services
- Routes - Routes between services
- Authenticators - Authentication

---

## ✅ What Was Modified

### Modified Files:

#### 1. `tower_cli/api.py`
**Changes:**
- Added `_detect_api_type()` method for AAP 2.x auto-detection
- Modified `get_prefix()` to support `/api/controller/v2/`
- Caching of detected API type for performance

**How it works:**
```python
# On first access, automatically detects:
# 1. Try /api/controller/v2/ping/ (AAP 2.x)
# 2. If fails, use /api/v2/ (Legacy Tower)
# 3. Caches result for subsequent requests
```

#### 2. `tower_cli/resources/instance.py`
**Changes:**
- Added mesh topology fields: `node_type`, `node_state`, `listener_port`
- Added monitoring fields: `cpu`, `memory`, `last_seen`
- New command: `tower-cli instance health` - Verify instance/gateway health
- New command: `tower-cli instance jobs` - List running jobs

**Added Fields:**
```python
node_type              # control, execution, hop (gateway)
node_state             # ready, unavailable, installed
listener_port          # Receptor mesh port (default: 27199)
cpu                    # CPU usage %
memory                 # Memory usage bytes
last_seen              # Last contact timestamp
```

#### 3. `tower_cli/resources/gateway.py` ⭐ NEW
**New Resource** for AAP 2.6 Gateway Service Nodes:

**Available Commands:**
```bash
tower-cli gateway list           # List service nodes
tower-cli gateway get            # Service node details
tower-cli gateway clusters       # List service clusters
tower-cli gateway routes         # List routes
tower-cli gateway services       # List services
tower-cli gateway status         # Overall gateway status
```

**Note:** Requires elevated RBAC permissions on AAP 2.6

#### 4. `tower_cli/constants.py`
**Change:** Version updated to `3.3.11`

---

## 🚀 How to Use with AAP 2.6

### Basic Configuration

```bash
# No special configuration needed!
# CLI automatically detects AAP 2.6

tower-cli config host https://aap.example.com
tower-cli config oauth_token YOUR_TOKEN
# or
tower-cli config username admin
tower-cli config password mypass
```

### Instance Commands (Controller API)

#### List Instances by Type
```bash
# All instances
tower-cli instance list

# Only control nodes
tower-cli instance list --node-type control

# Only execution nodes
tower-cli instance list --node-type execution

# Only hop nodes (gateway mesh)
tower-cli instance list --node-type hop
```

#### Instance Details
```bash
# By hostname
tower-cli instance get --hostname aip-controller-prod-01.myDomain

# Output shows all AAP 2.6 fields:
# - node_type, node_state
# - listener_port, protocol
# - cpu, memory, last_seen
# - peers, reverse_peers
# - jobs_running, jobs_total
```

#### Health Check (New)
```bash
# Verify node health
tower-cli instance health --id 1
tower-cli instance health --hostname aip-exnode-prod-01

# Output in JSON format
tower-cli instance health --id 3 --format json
```

#### Jobs Running (New)
```bash
# List running jobs on a node
tower-cli instance jobs --id 3
tower-cli instance jobs --hostname aip-exnode-prod-01

# With JSON format
tower-cli instance jobs --id 3 --format json
```

### Gateway Commands (Gateway API)

#### Service Nodes
```bash
# List gateway service nodes
tower-cli gateway list

# Service node details
tower-cli gateway get --id 1
tower-cli gateway get --name gateway-node-01
```

#### Gateway Services
```bash
# List all services
tower-cli gateway services

# List clusters
tower-cli gateway clusters

# List routes
tower-cli gateway routes

# Overall gateway status
tower-cli gateway status
```

**⚠️ Note:** Gateway commands require elevated RBAC permissions. If you get "403 Forbidden", contact your AAP administrator.

---

## 📊 Differences between Legacy Tower and AAP 2.6

| Aspect | Tower 3.x (Legacy) | AAP 2.6 |
|---------|-------------------|---------|
| API Endpoint | `/api/v2/` | `/api/controller/v2/` + `/api/gateway/v1/` |
| Instances | Only execution nodes | control, execution, hop |
| Gateway | Not available | Service Nodes, Routes, Clusters |
| Mesh Topology | Limited | Complete (receptor-based) |
| Auto-detect | No | ✅ Yes |

---

## 🔍 Verify API Type

To see which API is detected:

```bash
# With verbose mode, shows detected type
tower-cli instance list -v

# Output includes:
# "Detected AAP 2.x API (/api/controller/v2/)"
# or
# "Using legacy API (/api/v2/)"
```

---

## 🐛 Troubleshooting

### Problem: "The requested object could not be found" on instance list

**Cause:** Using AAP 2.6 but tower-cli doesn't detect new API
**Solution:**
```bash
# Verify host is correct
tower-cli config host https://correct-aap-host

# Test endpoint manually
curl -k "https://your-aap/api/controller/v2/ping/"
```

### Problem: "403 Forbidden" on gateway commands

**Cause:** Insufficient RBAC permissions for Gateway API
**Solution:** Contact AAP administrator to request gateway permissions

### Problem: CLI still uses /api/v2/

**Cause:** API type cache is set to legacy
**Solution:**
```bash
# Restart CLI or clear Python cache
python -c "from tower_cli.conf import settings; settings._api_type = None"

# Or use a new shell session
```

---

## 📝 Example AAP 2.6 Output

### Instance List
```
== ================================== ======== ================= =========
id              hostname              capacity node_type         enabled
== ================================== ======== ================= =========
 1 aip-controller-prod-01.myDomain      136 control              true
 2 aip-controller-prod-02.myDomain      136 control              true
 3 aip-exnode-prod-01.myDomain          136 execution            true
 4 aip-exnode-prod-02.myDomain          136 execution            true
== ================================== ======== ================= =========
```

### Instance Get (JSON)
```json
{
  "id": 3,
  "hostname": "aip-exnode-prod-01.myDomain",
  "node_type": "execution",
  "node_state": "ready",
  "capacity": 136,
  "consumed_capacity": 0,
  "enabled": true,
  "listener_port": 27199,
  "protocol": "tcp",
  "cpu": "4.0",
  "memory": 16494313472,
  "last_seen": "2026-01-21T10:10:37.278401Z",
  "jobs_running": 0,
  "jobs_total": 543,
  "peers": [],
  "reverse_peers": [1, 2]
}
```

### Instance Health
```json
{
  "id": 3,
  "hostname": "aip-exnode-prod-01.myDomain",
  "capacity": 136,
  "consumed_capacity": 0,
  "enabled": true,
  "node_type": "execution",
  "node_state": "ready"
}
```

---

## ✅ Compatibility

| Version | Support | Notes |
|----------|----------|------|
| AAP 2.6+ | ✅ Complete | Auto-detect, all features |
| AAP 2.0-2.5 | ✅ Partial | Controller API, no gateway API |
| Tower 3.8+ | ✅ Complete | Uses legacy API automatically |
| Tower < 3.6 | ✅ Base | Mesh fields not available |

**Backward Compatible:** Works with all previous versions!

---

## 🎓 Best Practices

### 1. Use OAuth Token for AAP 2.6
```bash
tower-cli config oauth_token YOUR_TOKEN
# More secure than username/password
```

### 2. Filter by Node Type
```bash
# Instead of manually parsing output
tower-cli instance list --node-type execution --format json | jq '.results[].hostname'
```

### 3. Verbose Mode for Debug
```bash
# Shows called URLs and responses
tower-cli instance list -vvv
```

### 4. JSON Format for Scripts
```bash
# Easier to parse
tower-cli instance list --format json | jq '.results[] | {id, hostname, node_type}'
```

---

## 📚 Additional Documentation

- **QUICK_START_EN.md** - Quick usage guide
- **DEVELOPMENT_GUIDE_EN.md** - Development guide
- **GATEWAY_SUPPORT_EN.md** - Gateway mesh support (Tower 3.6+)
- **README_EN.md** - English introduction

---

## 🔄 Migration from Previous Versions

No migration needed! Simply upgrade:

```bash
cd /myData/git/pythonVENV/ansible-tower-cli-3.3.9
pip install --upgrade .

# Verify version
tower-cli --version
# Output: Tower CLI 3.3.11
```

---

## ⚠️ Known Limitations

1. **Gateway API requires elevated permissions** - Service nodes, routes, clusters require admin roles
2. **API type cache** - API type is cached; restart CLI if you change host
3. **Mesh visualizer** - Available in API but not yet implemented in tower-cli

---

## 🚀 Future Developments

- [ ] `mesh-visualizer` command to visualize topology
- [ ] Complete support for receptor addresses
- [ ] Advanced gateway commands (create/modify service_nodes)
- [ ] Integration with AAP 2.x Execution Environments

---

**Version**: 3.3.11
**Date**: 2026-01-21
**Compatibility**: AAP 2.x, Tower 3.x, AWX
**Requires**: Python 3.6+, requests, click
**Author**: rUser75
**Project**: https://github.com/rUser75/tower-cli
