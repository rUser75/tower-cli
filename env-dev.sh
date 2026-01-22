#!/bin/bash
# Tower CLI Development Environment Setup
# This script sets up your shell environment to use tower-cli without installation

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Add the project directory to PYTHONPATH
export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH}"

# Create aliases for tower-cli and awx-cli
alias tower-cli="python -c 'from tower_cli.cli.run import cli; cli()'"
alias awx-cli="python -c 'from tower_cli.cli.run import cli; cli()'"

echo "✅ Tower CLI Development Environment activated!"
echo ""
echo "PYTHONPATH: ${PYTHONPATH}"
echo ""
echo "Available commands:"
echo "  - tower-cli --version"
echo "  - tower-cli --help"
echo "  - tower-cli instance list"
echo ""
echo "To deactivate, close this terminal or run:"
echo "  unset PYTHONPATH"
echo "  unalias tower-cli awx-cli"
