#!/bin/sh
# dotagents installer: the agent team, its skills and the opencode base config.
#
#   curl -fsSL https://raw.githubusercontent.com/mfouesneau/dotagents/main/install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/mfouesneau/dotagents/main/install.sh | sh -s -- --with-aw --dry-run
#
# Without options it installs the shared skills, and the agents for every harness found on this machine.
# Run with --help for the options.
set -eu

DA_REPO="mfouesneau/dotagents"
DA_PINNED="0.6.0"   # the release this script installs by default (kept in step by tools/release.py)

usage() {
    cat <<USAGE
dotagents installer (installs dotagents $DA_PINNED unless --version says otherwise)

  sh install.sh [options]          or   curl -fsSL <url>/install.sh | sh -s -- [options]

  (no option)         shared skills (~/.agents/skills) + agents for every harness found
                      (opencode also gets the base config, written only where you have none)
  --opencode          agents only for the harnesses named (any of these three; default: all found)
  --claude-code
  --omp
  --with-aw           install aw first (its installer, connected to the same harnesses)
  --replace-config    replace opencode base-config files that differ from the template (yours are backed up)
  --opencode-dir DIR  --claude-dir DIR  --omp-dir DIR  --skills-dir DIR   install somewhere else
  --version X         install release X instead of $DA_PINNED
  --dry-run           show what would be done; change nothing
  -h, --help          this text

Anything it replaces that it did not make is backed up first; safe to run again.
USAGE
}

die() { echo "dotagents installer: $*" >&2; exit 1; }

version="$DA_PINNED"; harnesses=""; with_aw=0; dry=""; replace=""; dirs=""
while [ $# -gt 0 ]; do
    case "$1" in
        --claude-code|--opencode|--omp) harnesses="$harnesses ${1#--}" ;;
        --with-aw) with_aw=1 ;;
        --replace-config) replace="--replace-config" ;;
        --opencode-dir|--claude-dir|--omp-dir|--skills-dir)
            [ $# -ge 2 ] || die "$1 needs a folder"; dirs="$dirs $1 $2"; shift ;;
        --version) [ $# -ge 2 ] || die "--version needs a version, e.g. 0.1.0"; version="${2#v}"; shift ;;
        --version=*) version="${1#*=}"; version="${version#v}" ;;
        --dry-run) dry="--dry-run" ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; die "unknown option: $1" ;;
    esac
    shift
done

# Python 3.8 or newer
PY=""
for p in python3 python; do
    if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null; then
        PY="$p"; break
    fi
done
[ -n "$PY" ] || die "dotagents needs Python 3.8 or newer; python3 was not found or is older"

fetch() {  # url file
    if command -v curl >/dev/null 2>&1; then curl -fsSL "$1" -o "$2"
    elif command -v wget >/dev/null 2>&1; then wget -q "$1" -O "$2"
    else die "need curl or wget to download dotagents"; fi
}

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT INT TERM

# 1. aw first: the agents use it
if [ "$with_aw" = 1 ]; then
    aw_flags="$dry"
    if [ -n "$harnesses" ]; then for h in $harnesses; do aw_flags="$aw_flags --$h"; done; else aw_flags="$aw_flags --all"; fi
    echo "== aw"
    fetch "${AW_INSTALLER_URL:-https://raw.githubusercontent.com/mfouesneau/aw/main/install.sh}" "$tmp/aw-install.sh" \
        || die "could not download the aw installer"
    # shellcheck disable=SC2086
    sh "$tmp/aw-install.sh" $aw_flags
    echo
fi

# 2. dotagents release
url="${DOTAGENTS_TARBALL:-https://github.com/$DA_REPO/archive/refs/tags/v$version.tar.gz}"
echo "== dotagents $version"
fetch "$url" "$tmp/dotagents.tar.gz" || die "could not download dotagents $version from $url"
mkdir "$tmp/src"
tar -xzf "$tmp/dotagents.tar.gz" -C "$tmp/src" || die "the download is not a readable archive"
src="$(find "$tmp/src" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
[ -n "$src" ] && [ -f "$src/build.py" ] || die "the archive has no build.py; nothing installed"

# every file listed in SHA256SUMS must be there and match (catches a damaged or partial download)
"$PY" - "$src" <<'PYCHECK' || die "checksum check failed; nothing installed"
import hashlib, sys
from pathlib import Path
root = Path(sys.argv[1])
bad = []
for line in (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    want, rel = line.split("  ", 1)
    p = root / rel
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
        bad.append(rel)
if bad:
    sys.exit("missing or different: " + ", ".join(bad[:10]))
PYCHECK
"$PY" "$src/build.py" --version | grep -qx "dotagents $version" || die "the download is not dotagents $version; nothing installed"

# 3. install
harness_args=""
[ -n "$harnesses" ] && harness_args="--harness$harnesses"
# shellcheck disable=SC2086
"$PY" "$src/build.py" --install $harness_args $replace $dirs $dry

if [ "$with_aw" = 0 ] && ! command -v aw >/dev/null 2>&1 && [ ! -f "$HOME/.agents/skills/agents-workspace/scripts/aw.py" ]; then
    echo
    echo "The agents use aw (agents workspace), which is not installed: run this installer again with --with-aw."
fi
