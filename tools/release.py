#!/usr/bin/env python3
"""Keep the release files in step.

    python3 tools/release.py           rewrite what is out of date
    python3 tools/release.py 0.2.0     set a new version first (build.py VERSION), then rewrite
    python3 tools/release.py --check   exit 1 and list what is out of date (the tests run this)

Kept in step: the version pinned in install.sh (= VERSION in build.py) and SHA256SUMS, the checksums of every file
in the repo (git ls-files: tracked and new, not ignored), which install.sh checks after downloading a release.

To release: add the version's section to the README changelog, run `python3 tools/release.py X.Y.Z`, run the
tests, commit, then `git tag vX.Y.Z && git push && git push --tags`. install.sh downloads the tag's archive.
"""

import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "build", "__pycache__", ".venv"}


def version():
    return re.search(r'(?m)^VERSION = "([^"]+)"', (ROOT / "build.py").read_text(encoding="utf-8")).group(1)


def repo_files():
    try:
        out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=str(ROOT),
                             check=True, capture_output=True).stdout.decode("utf-8")
        files = [f for f in out.split("\0") if f]
    except (OSError, subprocess.CalledProcessError):  # not a git checkout: every file but the usual leftovers
        files = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*")
                 if p.is_file() and not SKIP_DIRS & set(p.relative_to(ROOT).parts)]
    return sorted(f for f in files if f != "SHA256SUMS" and (ROOT / f).is_file())


def wanted():
    install = (ROOT / "install.sh").read_text(encoding="utf-8")
    files = {"install.sh": re.sub(r'(?m)^DA_PINNED="[^"]*"', 'DA_PINNED="%s"' % version(), install, count=1)}
    sums = []
    for rel in repo_files():
        data = files[rel].encode("utf-8") if rel in files else (ROOT / rel).read_bytes()
        sums.append("%s  %s" % (hashlib.sha256(data).hexdigest(), rel))
    files["SHA256SUMS"] = "\n".join(sums) + "\n"
    return files


def main(argv):
    check = "--check" in argv
    new = [a for a in argv if not a.startswith("-")]
    if new:
        if check or not re.match(r"^\d+\.\d+\.\d+$", new[0]):
            sys.exit("usage: release.py [X.Y.Z] | --check")
        build = ROOT / "build.py"
        build.write_text(re.sub(r'(?m)^VERSION = "[^"]*"', 'VERSION = "%s"' % new[0],
                                build.read_text(encoding="utf-8"), count=1), encoding="utf-8")
    stale = []
    for rel, text in wanted().items():
        path = ROOT / rel
        if path.exists() and path.read_text(encoding="utf-8") == text:
            continue
        stale.append(rel)
        if not check:
            path.write_text(text, encoding="utf-8")
    if check:
        if stale:
            print("out of date (run python3 tools/release.py): " + ", ".join(stale))
            return 1
        print("dotagents %s: release files are up to date" % version())
        return 0
    print("dotagents %s: %s" % (version(), ("updated " + ", ".join(stale)) if stale else "nothing to update"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
