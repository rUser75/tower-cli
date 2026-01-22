# Gateway Support for AAP 2.6+

## Overview

This modified version of `ansible-tower-cli` (v3.3.10) adds support for managing **gateways (hop nodes)** introduced in Ansible Tower 3.6+ and compatible with Ansible Automation Platform (AAP) 2.6+.

## Architecture

Gateways are NOT a separate resource, but an **extension of instances** through Ansible Tower's mesh topology. Nodes can be of three types:

- **execution**: Nodes that execute Ansible jobs
- **hop (gateway)**: Nodes that route traffic but don't execute jobs
- **hybrid**: Nodes that do both

## Changes Made

### 1. Modified File: `tower_cli/resources/instance.py`

Added new fields to support mesh topology:

#### New Fields:
```python
# Mesh topology
node_type           # Node type: execution, hop, hybrid
node_state          # Current state of the node in the mesh
listener_port       # Port for receptor listener (gateway)

# Advanced monitoring
cpu                 # CPU usage %
memory              # Memory usage %
last_seen           # Last connection timestamp
```

#### New Commands:
```bash
# Get health information of an instance/gateway
tower-cli instance health --instance <name_or_id>

# List running jobs on an instance
tower-cli instance jobs --instance <name_or_id>
```

### 2. Modified File: `tower_cli/constants.py`

Updated version to **3.3.10** to identify this modified version.

## Usage

### List all instances (including gateways)

```bash
tower-cli instance list
```

Output now includes the `node_type` field:
```
id  hostname            node_type   capacity  enabled
==  ==================  ==========  ========  =======
1   tower-exec-01       execution   100       true
2   tower-gateway-01    hop         0         true
3   tower-hybrid-01     hybrid      50        true
```

### Get details of a specific gateway

```bash
tower-cli instance get --hostname tower-gateway-01
```

or:

```bash
tower-cli instance get --id 2
```

### Verify gateway health

```bash
tower-cli instance health --instance tower-gateway-01
```

Example output:
```json
{
  "id": 2,
  "hostname": "tower-gateway-01",
  "node_type": "hop",
  "node_state": "ready",
  "capacity": 0,
  "consumed_capacity": 0,
  "enabled": true,
  "cpu": 15,
  "memory": 45,
  "listener_port": 27199
}
```

### List running jobs on an instance

```bash
tower-cli instance jobs --instance tower-exec-01
```

### Modify an instance to make it a gateway

```bash
tower-cli instance modify --hostname tower-exec-01 --node-type hop
```

### Filter by node type

```bash
# Only gateways (hop nodes)
tower-cli instance list --node-type hop

# Only execution nodes
tower-cli instance list --node-type execution

# Only hybrid nodes
tower-cli instance list --node-type hybrid
```

## Compatibility

### Supported Versions:
- ✅ Ansible Tower 3.6+
- ✅ AWX 9.0+
- ✅ AAP 2.6+

### Previous Versions:
For Tower versions < 3.6, the new fields will simply be ignored. The tool remains **backward compatible**.

## Installation

1. Navigate to the project directory:
```bash
cd /myData/git/pythonVENV/ansible-tower-cli-3.3.9
```

2. Install/Upgrade the package:
```bash
pip install --upgrade .
```

or for development:
```bash
pip install -e .
```

3. Verify installation:
```bash
tower-cli --version
# Output: Tower CLI 3.3.10
```

## Scenario Examples

### Scenario 1: Setting up a Gateway in DMZ

```bash
# Configure an existing node as a gateway
tower-cli instance modify \
  --hostname dmz-gateway-01 \
  --node-type hop \
  --listener-port 27199 \
  --enabled true

# Verify configuration
tower-cli instance health --instance dmz-gateway-01
```

### Scenario 2: Gateway Monitoring

```bash
# Monitoring script
#!/bin/bash

for gateway in $(tower-cli instance list --node-type hop --format id); do
    echo "Checking gateway $gateway..."
    tower-cli instance health --instance $gateway --format json
done
```

### Scenario 3: Identify Overloaded Nodes

```bash
# List instances with consumed capacity > 80%
tower-cli instance list --format human | awk '$5/$4 > 0.8'
```

## Technical Notes

### Differences from Separate "gateway.py" Approach

Instead of creating a new `gateway.py` file, we chose to extend `instance.py` because:

1. **Reflects the actual architecture** of Ansible Tower (endpoint `/instances/`)
2. **Backward compatible** - works with previous versions
3. **Less code duplication** - reuses existing logic
4. **Easier to maintain** - single point of management

### Error Handling

The code includes fallbacks to ensure compatibility:

- If the `/instances/{id}/health/` endpoint doesn't exist (Tower < 3.6), a response is constructed from base fields
- If the `/instances/{id}/jobs/` endpoint doesn't exist, a query is made on jobs with a filter for `execution_node`

## Testing

To test the changes:

```bash
# Test connection
tower-cli config host https://your-tower-host
tower-cli config username your-username
tower-cli config password your-password
tower-cli config verify_ssl false

# Test base commands
tower-cli instance list
tower-cli instance get --id 1

# Test new commands (requires Tower 3.6+)
tower-cli instance health --instance 1
tower-cli instance jobs --instance 1
```

## Troubleshooting

### Error: "Field 'node_type' not found"
- Solution: Your Tower version doesn't support mesh topology. Fields will be ignored.

### Error: "The requested object could not be found" on health/jobs
- Solution: Normal on Tower < 3.6. The command will use automatic fallback.

### Gateways are not shown
- Check: `tower-cli instance list --all-pages`
- Gateways might be on subsequent pages

## Contributions

This is a modified version to support AAP 2.6+. To contribute:

1. Test the changes in your environment
2. Report bugs or feature requests
3. Propose code improvements

## License

Maintains the original Apache 2.0 license of ansible-tower-cli.

---
**Version**: 3.3.10 (with gateway support)
**Date Modified**: 2026-01-21
**Compatibility**: Ansible Tower 3.6+ / AWX 9.0+ / AAP 2.6+
**Author**: rUser75
**Project**: https://github.com/rUser75/tower-cli
