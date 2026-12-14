#!/bin/bash
# compile.sh - Basic wrapper to compile a LaTeX file with tectonic

if [ -z "$1" ]; then
  echo "Usage: ./scripts/compile.sh <filename.tex>"
  exit 1
fi

# Prioritize local binary, then system PATH
BIN_DIR="$(dirname "$0")/../bin"
BINARY="$BIN_DIR/tectonic"

if [ -f "$BINARY" ]; then
    T_CMD="$BINARY"
elif command -v tectonic >/dev/null 2>&1; then
    T_CMD="tectonic"
else
    echo "Tectonic not found. Attempting automatic setup..."
    "$(dirname "$0")/setup.sh"
    
    # Re-check after setup
    if [ -f "$BINARY" ]; then
        T_CMD="$BINARY"
    elif command -v tectonic >/dev/null 2>&1; then
        T_CMD="tectonic"
    else
        echo "Automatic setup failed. Please check your internet connection or install Tectonic manually."
        exit 1
    fi
fi

"$T_CMD" "$1"
