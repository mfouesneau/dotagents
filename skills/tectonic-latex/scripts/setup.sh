#!/bin/bash
# setup.sh - Install Tectonic binary if not present in system PATH

BIN_DIR="$(dirname "$0")/../bin"
BINARY="$BIN_DIR/tectonic"

# 1. Check if tectonic is already available
if command -v tectonic >/dev/null 2>&1; then
    echo "Tectonic is already installed in the system PATH. Skipping download."
    exit 0
fi

# 2. Check if local binary already exists
if [ -f "$BINARY" ]; then
    echo "Local Tectonic binary found at $BINARY. Skipping download."
    exit 0
fi

echo "Tectonic not found. Attempting to download portable binary..."

# 3. Detect OS and Arch
OS=$(uname -s | tr '[:upper:]' '[:lower:]')
ARCH=$(uname -m)

case "$OS" in
    darwin)
        if [ "$ARCH" = "arm64" ]; then
            PLATFORM="aarch64-apple-darwin"
        elif [ "$ARCH" = "x86_64" ]; then
            PLATFORM="x86_64-apple-darwin"
        else
            echo "Unsupported macOS architecture: $ARCH"
            exit 1
        fi
        ;;
    linux)
        if [ "$ARCH" = "arm64" ] || [ "$ARCH" = "aarch64" ]; then
            PLATFORM="aarch64-unknown-linux-gnu"
        elif [ "$ARCH" = "x86_64" ]; then
            PLATFORM="x86_64-unknown-linux-gnu"
        else
            echo "Unsupported Linux architecture: $ARCH"
            exit 1
        fi
        ;;
    *)
        echo "Unsupported OS: $OS. Please install Tectonic manually: https://tectonic-typesetting.github.io/"
        exit 1
        ;;
esac

# 4. Fetch latest release version from GitHub API
echo "Fetching latest release metadata..."
LATEST_VERSION=$(curl -s https://api.github.com/repos/tectonic-typesetting/tectonic/releases/latest | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')

if [ -z "$LATEST_VERSION" ]; then
    echo "Failed to fetch latest version from GitHub."
    exit 1
fi

echo "Latest version: $LATEST_VERSION"

# 5. Download and unpack
# The assets usually follow the pattern: tectonic-<version>-<platform>.tar.gz
URL="https://github.com/tectonic-typesetting/tectonic/releases/download/${LATEST_VERSION}/tectonic-${LATEST_VERSION}-${PLATFORM}.tar.gz"

echo "Downloading from $URL..."
curl -L "$URL" -o "tectonic.tar.gz"

if [ $? -ne 0 ]; then
    echo "Download failed."
    exit 1
fi

echo "Unpacking binary..."
tar -xzf tectonic.tar.gz
# The tarball usually contains the binary at the root or in a folder. 
# We'll try to find the 'tectonic' binary and move it to our bin folder.
find . -type f -name "tectonic" -exec mv {} "$BINARY" \;

rm tectonic.tar.gz

if [ -f "$BINARY" ]; then
    chmod +x "$BINARY"
    echo "Successfully installed Tectonic to $BINARY"
else
    echo "Failed to extract Tectonic binary."
    exit 1
fi
