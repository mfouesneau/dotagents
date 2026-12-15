#!/usr/bin/env python3
"""Keep the release files in step.

    python3 tools/release.py           rewrite what is out of date
    python3 tools/release.py 0.2.0     set a new version first (build.py VERSION, the README changelog's
                                       "### Unreleased" heading becomes "### 0.2.0 (<today>)"), then rewrite
    python3 tools/release.py --check   exit 1 and list what is out of date (the tests run this)
    python3 tools/release.py --tag     tag the release: only on a clean, committed tree whose release files are
                                       up to date and whose tests pass; never commits or pushes

Kept in step: the version pinned in install.sh (= VERSION in build.py) and SHA256SUMS, the checksums of every file
in the repo (git ls-files: tracked and new, not ignored), which install.sh checks after downloading a release.

To release: write the changes under "### Unreleased" in the README changelog as you go, then
    python3 tools/release.py X.Y.Z          (names that section, sets the version, runs the tests)
    git add -A && git commit -m "…"         (yourself)
    python3 tools/release.py --tag          (tags vX.Y.Z, or refuses and changes nothing)
    git push && git push --tags             (yourself)
install.sh downloads the tag's archive.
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


def run_tests():
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "tests"], cwd=str(ROOT),
                       capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()[-1:]


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=str(ROOT), capture_output=True, text=True)


def tag():
    """Tag v<VERSION> on HEAD, or refuse with the reason and change nothing."""
    v = version()
    problems = []
    if git("status", "--porcelain").stdout.strip():
        problems.append("uncommitted changes: commit the release first")
    if any((ROOT / rel).read_text(encoding="utf-8") != text if (ROOT / rel).exists() else True
           for rel, text in wanted().items()):
        problems.append("release files out of date: run python3 tools/release.py %s" % v)
    if not re.search(r"(?m)^### %s \(" % re.escape(v), (ROOT / "README.md").read_text(encoding="utf-8")):
        problems.append("no changelog section for %s" % v)
    if git("rev-parse", "-q", "--verify", "refs/tags/v%s" % v).returncode == 0:
        problems.append("tag v%s already exists" % v)
    if not problems:
        ok, last = run_tests()
        if not ok:
            problems.append("tests fail: " + " ".join(last))
    if problems:
        print("not tagged:\n  " + "\n  ".join(problems))
        return 1
    r = git("tag", "v%s" % v)
    if r.returncode:
        print("not tagged: " + r.stderr.strip())
        return 1
    print("tagged v%s at %s. Push when ready: git push && git push --tags" % (v, git("rev-parse", "--short", "HEAD").stdout.strip()))
    return 0


def main(argv):
    if "--tag" in argv:
        return tag()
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
    if new:
        ok, last = run_tests()
        if not ok:
            print("tests fail: %s\nfix them before committing the release" % " ".join(last))
            return 1
        print("tests pass. Next: commit (git add -A && git commit -m \"dotagents %s\"), "
              "then python3 tools/release.py --tag" % new[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
