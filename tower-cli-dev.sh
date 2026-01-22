#!/bin/bash
# Tower CLI Development Wrapper
# Usa tower-cli dalla directory corrente senza installazione globale

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Esegui tower-cli come modulo Python dalla directory corrente
cd "$SCRIPT_DIR"
python -c "import sys; sys.path.insert(0, '.'); from tower_cli.cli.run import cli; cli()" "$@"
