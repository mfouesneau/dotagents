#!/usr/bin/env python3
"""Keep the release files in step.

    python3 tools/release.py           rewrite what is out of date
    python3 tools/release.py 0.2.0     set a new version first (build.py VERSION, the README changelog's
                                       "### Unreleased" heading becomes "### 0.2.0 (<today>)"), then rewrite
    python3 tools/release.py --check   exit 1 and list what is out of date (the tests run this)

Kept in step: the version pinned in install.sh (= VERSION in build.py) and SHA256SUMS, the checksums of every file
in the repo (git ls-files: tracked and new, not ignored), which install.sh checks after downloading a release.

To release: write the changes under "### Unreleased" in the README changelog as you go, run
`python3 tools/release.py X.Y.Z` (it names that section and refuses when the version has no changelog entry), run
the tests, commit, then `git tag vX.Y.Z && git push && git push --tags`. install.sh downloads the tag's archive.
--check also fails when the current version has no changelog section.
"""

import datetime as dt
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


def changelog(text, version, day):
    """README text with "### Unreleased" named after the version; None when the version would have no entry."""
    if re.search(r"(?m)^### %s \(" % re.escape(version), text):
        return text  # already named (a re-run)
    if not re.search(r"(?m)^### Unreleased\s*$", text):
        return None
    return re.sub(r"(?m)^### Unreleased\s*$", "### %s (%s)" % (version, day), text, count=1)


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
        readme = ROOT / "README.md"
        named = changelog(readme.read_text(encoding="utf-8"), new[0], dt.date.today().isoformat())
        if named is None:
            sys.exit("README.md has no \"### Unreleased\" section for %s: write the changes there first" % new[0])
        readme.write_text(named, encoding="utf-8")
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
    if check and not re.search(r"(?m)^### %s \(" % re.escape(version()),
                               (ROOT / "README.md").read_text(encoding="utf-8")):
        stale.append("README.md (no changelog section for %s)" % version())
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
