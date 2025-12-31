#!/bin/bash
#
# Window Layout Manager - Shell Wrapper
# 
# Usage:
#   ./layout.sh capture [config]  - Save current layout
#   ./layout.sh restore [config]  - Restore saved layout
#   ./layout.sh list              - List current windows
#

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/layout.py"

# Check for Python 3
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "Error: Python 3 is required but not found."
    exit 1
fi

# Check for PyYAML
$PYTHON -c "import yaml" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "PyYAML not found. Installing..."
    pip3 install pyyaml --user
fi

# Run the Python script
$PYTHON "$PYTHON_SCRIPT" "$@"
