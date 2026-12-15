#!/usr/bin/env python3
"""dotagents: build the agent team for every harness from one persona source, and install it.

    python3 build.py                       write build/<harness>/agents/*.md (nothing installed)
    python3 build.py --install --dry-run   show what would be installed where
    python3 build.py --install             install skills, agents and the opencode base config

Sources: personas/<name>.md (frontmatter: name, description, per-harness settings; body: the prompt in every
harness; personas/_shared.md is appended to every prompt), commands/<name>.md (slash commands, written for every
harness), permissions.yml (opencode rules shared by every agent), skills/<skill>/ (installed to the shared skills
folder that opencode, oh-my-pi and Codex read; Claude Code reads it through the link `aw install` makes) and
opencode/ (the opencode base config: opencode.jsonc and commands; opencode/skills/ holds the skills about opencode
itself, installed like the shared skills into <opencode-dir>/skills/).

Targets (override with the options):
    skills       <--skills-dir, default ~/.agents/skills>/<skill>/          always
    opencode     <--opencode-dir, default ~/.config/opencode>/agents/<name>.md and the base config
    claude-code  <--claude-dir, default ~/.claude>/agents/<name>.md
    omp          <--omp-dir, default ~/.omp/agent>/agents/<name>.md
    commands     <harness folder>/commands/<name>.md for each harness above
Without --harness, agents go to every harness found on this machine (its command on PATH or its folder present).

Replacing: agents and skills this script wrote (they carry MARK / SKILL_MARK) are replaced silently; anything else is
first moved to .backup-dotagents-<time>/ beside the folder written to. A skill's .venv and .env survive reinstalls;
a skill with a pyproject.toml gets its own .venv (uv if installed, else venv + pip). The opencode base config is a
starting point you then edit: a file is written only when it does not exist yet; one that differs is left alone
unless --replace-config (then it is backed up first). Standard library only (Python 3.8+).
"""

import argparse
import datetime as dt
import json
import os
import shutil
import sys
from pathlib import Path

import re

VERSION = "0.7.0"  # set by tools/release.py


def _scalar(text):
    text = text.strip()
    if not text:
        return None
    if text[0] in "\"'":
        if text[0] == '"':
            return json.loads(text)
        return text[1:-1].replace("''", "'")
    if text == "{}":
        return {}
    if text.startswith("[") and text.endswith("]"):
        return [_scalar(x) for x in _split_flow(text[1:-1])]
    if text.startswith("{") and text.endswith("}"):
        out = {}
        for item in _split_flow(text[1:-1]):
            k, _, v = item.partition(":")
            out[k.strip()] = _scalar(v)
        return out
    return {"true": True, "false": False, "null": None}.get(text, text)


def _strip_comment(text):
    """Drop a trailing `# comment` (a # at the start or after a space, outside quotes)."""
    quote = None
    for i, ch in enumerate(text):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or text[i - 1] in " \t"):
            return text[:i].rstrip()
    return text


def _split_flow(text):
    """Split 'a, "b, c", d' on top-level commas."""
    parts, cur, quote, depth = [], "", None, 0
    for ch in text:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            cur += ch
        elif ch in "[{":
            depth += 1
            cur += ch
        elif ch in "]}":
            depth -= 1
            cur += ch
        elif ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def parse_frontmatter(text, where):
    """The YAML subset personas use: `key: value`, `key: >-` folded text, nested mappings by indentation,
    `[a, b]` and `{k: v}` flow values, `- {...}` list items, # comments. Standard library only."""
    root = {}
    stack = [(-1, root)]  # (indent, container)
    lines = text.split("\n")
    i = 0

    def value_of(text):
        try:
            return _scalar(text)
        except (ValueError, IndexError) as e:
            sys.exit("%s, line %d: cannot read value %r (%s)" % (where, i, text, e))

    while i < len(lines):
        raw = lines[i]
        i += 1
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        while stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1]
        if line.startswith("- "):
            if not isinstance(parent, list):
                sys.exit("%s, line %d: list item outside a list: %r" % (where, i, raw))
            parent.append(value_of(_strip_comment(line[2:])))
            continue
        m = re.match(r"^([A-Za-z0-9_.-]+):(?:\s+(.*))?$", line)
        if not m or isinstance(parent, list):
            sys.exit("%s, line %d: cannot read %r" % (where, i, raw))
        key, value = m.group(1), (m.group(2) or "").strip()
        value = _strip_comment(value)
        if value in (">-", ">", "|", "|-"):
            block = []
            while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip(" ")) > indent):
                block.append(lines[i].strip())
                i += 1
            parent[key] = (" " if value.startswith(">") else "\n").join(b for b in block if b)
        elif value and not value.startswith("#"):
            parent[key] = value_of(value)
        else:  # a nested mapping or list follows
            nxt = next((l for l in lines[i:] if l.strip() and not l.lstrip().startswith("#")), "")
            child = [] if nxt.strip().startswith("- ") else {}
            parent[key] = child
            stack.append((indent, child))
    return root

ROOT = Path(__file__).resolve().parent
MARK = "generated by dotagents"
SKILL_MARK = ".dotagents"
LEGACY_MARKS = ("generated by agents-config",)  # the repo's name before dotagents
LEGACY_SKILL_MARKS = (".agents-config",)
COMMANDS = {"opencode": "opencode", "claude-code": "claude", "omp": "omp"}
HARNESSES = ("opencode", "claude-code", "omp")


def load_personas():
    out = []
    shared = ROOT / "personas" / "_shared.md"  # appended to every agent's prompt
    tail = ("\n" + shared.read_text(encoding="utf-8").strip() + "\n") if shared.exists() else ""
    for path in sorted(p for p in (ROOT / "personas").glob("*.md") if not p.name.startswith("_")):
        _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
        fm = parse_frontmatter(head, path)
        if fm.get("name") != path.stem:
            sys.exit("%s: name must be %r" % (path, path.stem))
        out.append((fm, body.lstrip("\n").rstrip("\n") + "\n" + tail if tail else body.lstrip("\n")))
    return out


def note(name):
    return "<!-- %s: edit personas/%s.md in the dotagents repo, then run build.py -->\n\n" % (MARK, name)


def folded(text):
    return "description: >-\n  " + " ".join(str(text).split()) + "\n"


def shared_permissions():
    """head and tail rules from permissions.yml (see its comments for the order)."""
    return parse_frontmatter((ROOT / "permissions.yml").read_text(encoding="utf-8"), ROOT / "permissions.yml")


def opencode_permissions(fm):
    shared = shared_permissions()
    rules = (shared.get("head") or []) + ((fm.get("opencode") or {}).get("permissions") or []) + (shared.get("tail") or [])
    return [dict(r, resource=str(r["resource"]).replace("{name}", fm["name"])) for r in rules]


def opencode_agent(fm, body):
    oc = fm.get("opencode") or {}
    head = folded(fm["description"]) + "mode: %s\n" % oc.get("mode", "all")
    perms = opencode_permissions(fm)
    if perms:
        head += "permissions:\n" + "".join(
            '  - { action: %s, resource: %s, effect: %s }\n'
            % (json.dumps(p["action"]), json.dumps(p["resource"]), p["effect"]) for p in perms)
    return "---\n" + head + "---\n\n" + note(fm["name"]) + body


def claude_agent(fm, body):
    cc = fm.get("claude") or {}
    head = "name: %s\n" % fm["name"] + "description: %s\n" % json.dumps(" ".join(str(fm["description"]).split()))
    if cc.get("tools"):
        head += "tools: %s\n" % cc["tools"]
    if cc.get("skills"):
        head += "skills:\n" + "".join("  - %s\n" % s for s in cc["skills"])
    head += "model: %s\n" % cc.get("model", "inherit")
    return "---\n" + head + "---\n\n" + note(fm["name"]) + body


def omp_agent(fm, body):
    om = fm.get("omp") or {}
    head = "name: %s\n" % fm["name"] + "description: %s\n" % json.dumps(" ".join(str(fm["description"]).split()))
    if om.get("tools"):
        head += "tools: %s\n" % om["tools"]
    if om.get("model"):
        head += "model: %s\n" % om["model"]
    return "---\n" + head + "---\n\n" + note(fm["name"]) + body


MAKERS = {"opencode": opencode_agent, "claude-code": claude_agent, "omp": omp_agent}


def load_commands():
    """commands/<name>.md: frontmatter (description, argument-hint, per-harness settings) + the prompt."""
    out = []
    for path in sorted((ROOT / "commands").glob("*.md")) if (ROOT / "commands").is_dir() else []:
        _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
        fm = parse_frontmatter(head, path)
        fm["name"] = path.stem
        out.append((fm, body.lstrip("\n")))
    return out


def command_note(name):
    return "<!-- %s: edit commands/%s.md in the dotagents repo, then run build.py -->\n\n" % (MARK, name)


def command(h, fm, body):
    """The same slash command for each harness: opencode can run it as a given agent; Claude Code and oh-my-pi run
    it in the current session."""
    own = fm.get({"claude-code": "claude"}.get(h, h)) or {}
    head = "description: %s\n" % json.dumps(" ".join(str(fm["description"]).split()), ensure_ascii=False)
    if fm.get("argument-hint"):
        head += "argument-hint: %s\n" % json.dumps(str(fm["argument-hint"]), ensure_ascii=False)
    if h == "opencode" and own.get("agent"):
        head += "agent: %s\n" % own["agent"]
    return "---\n" + head + "---\n\n" + command_note(fm["name"]) + body


def build():
    """Every generated file, keyed by (harness, path under the harness folder)."""
    files = {}
    for fm, body in load_personas():
        for h in HARNESSES:
            files[(h, "agents/%s.md" % fm["name"])] = MAKERS[h](fm, body)
    for fm, body in load_commands():
        for h in HARNESSES:
            files[(h, "commands/%s.md" % fm["name"])] = command(h, fm, body)
    out = ROOT / "build"
    if out.exists():
        shutil.rmtree(out)
    for (h, rel), text in files.items():
        p = out / h / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return files


KEEP_ON_REINSTALL = (".venv", ".env")  # a skill's own environment and its local keys survive reinstalls


def python_env(skill):
    """A skill with a pyproject.toml gets its own .venv with the skill installed into it (uv if present)."""
    import subprocess
    venv = skill / ".venv"
    py = venv / "bin" / "python"
    try:
        if shutil.which("uv"):
            if not py.exists():
                subprocess.run(["uv", "venv", str(venv)], check=True, capture_output=True)
            subprocess.run(["uv", "pip", "install", "--python", str(py), "-e", str(skill)], check=True,
                           capture_output=True)
        else:
            if not py.exists():
                subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True, capture_output=True)
            subprocess.run([str(py), "-m", "pip", "install", "-q", "-e", str(skill)], check=True, capture_output=True)
        print("  python env   %s (%s)" % (venv, "uv" if shutil.which("uv") else "venv + pip"))
    except (subprocess.CalledProcessError, OSError) as e:
        err = getattr(e, "stderr", b"") or b""
        print("  WARNING: could not set up %s: %s %s" % (venv, e, err.decode(errors="replace")[-300:]))


def detect_harnesses(args):
    """Harnesses found on this machine: the command is on PATH or its folder exists."""
    dirs = {"opencode": args.opencode_dir, "claude-code": args.claude_dir,
            "omp": str(Path(args.omp_dir).expanduser().parent)}  # ~/.omp (agents go to ~/.omp/agent/agents)
    return [h for h in HARNESSES if shutil.which(COMMANDS[h]) or Path(dirs[h]).expanduser().exists()]


def config_changes(args):
    """The opencode base config: (files to write, notes on files left alone)."""
    src_dir = ROOT / "opencode"
    if "opencode" not in args.harness or not src_dir.is_dir():
        return [], []
    dest_dir = Path(args.opencode_dir).expanduser()
    plan, kept = [], []
    for src in sorted(p for p in src_dir.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                      and p.relative_to(src_dir).parts[0] != "skills"):  # opencode/skills/ install as skills
        dest = dest_dir / src.relative_to(src_dir)
        if not dest.exists() and not dest.is_symlink():
            plan.append((src, dest, False, "%-11s %s  (base config)" % ("config", dest)))
        elif not dest.is_symlink() and dest.read_bytes() == src.read_bytes():
            continue  # a link (even a broken one) is yours: kept, or moved to the backup, never written through
        elif args.replace_config:
            plan.append((src, dest, True, "%-11s %s  (replaces your version: backed up)" % ("config", dest)))
        else:
            kept.append("%-11s %s  kept: differs from opencode/%s (--replace-config to replace it)"
                        % ("config", dest, src.relative_to(src_dir)))
    return plan, kept


def install(files, args):
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    targets = {"opencode": Path(args.opencode_dir).expanduser(),
               "claude-code": Path(args.claude_dir).expanduser(),
               "omp": Path(args.omp_dir).expanduser()}
    plan = []
    for (h, rel), text in sorted(files.items()):
        if h not in args.harness:
            continue
        dest = targets[h] / rel
        if dest.exists() and dest.read_text(encoding="utf-8", errors="replace") == text:
            continue
        foreign = dest.exists() and not any(m in dest.read_text(encoding="utf-8", errors="replace")
                                             for m in (MARK,) + LEGACY_MARKS)
        plan.append((dest, text, foreign, "%-11s %s%s" % (h, dest, "  (replaces a file not made here: backed up)"
                                                             if foreign else "")))
    skill_sources = [(ROOT / "skills", Path(args.skills_dir).expanduser())]
    if "opencode" in args.harness:  # skills about opencode itself
        skill_sources.append((ROOT / "opencode" / "skills", Path(args.opencode_dir).expanduser() / "skills"))
    skill_plan = []
    for src in sorted(p for d, _ in skill_sources if d.is_dir() for p in d.iterdir() if (p / "SKILL.md").exists()):
        dest = dict(skill_sources)[src.parent] / src.name
        same = dest.is_dir() and all((dest / f.relative_to(src)).exists() and
                                     (dest / f.relative_to(src)).read_bytes() == f.read_bytes()
                                     for f in src.rglob("*") if f.is_file())
        ours = any((dest / m).exists() for m in (SKILL_MARK,) + LEGACY_SKILL_MARKS)
        if same and (dest / SKILL_MARK).exists():
            continue
        foreign = dest.exists() and not ours
        skill_plan.append((src, dest, foreign, "%-11s %s%s" % ("skill", dest, "  (replaces a folder not made here: "
                                                                               "backed up)" if foreign else "")))
    # retired: what an earlier dotagents installed (it carries the marker) and this one no longer ships
    retire = []
    for h in args.harness:
        for sub in ("agents", "commands"):
            folder = targets[h] / sub
            for f in sorted(folder.glob("*.md")) if folder.is_dir() else []:
                if (h, "%s/%s" % (sub, f.name)) in files or f.is_symlink() or not f.is_file():
                    continue  # still shipped, or a link (never ours)
                if any(m in f.read_text(encoding="utf-8", errors="replace") for m in (MARK,) + LEGACY_MARKS):
                    retire.append((f, "%-11s %s  (no longer in dotagents: moved to the backup)" % ("retired", f)))
    for src_dir, dest_dir in skill_sources:
        shipped = {p.name for p in src_dir.iterdir()} if src_dir.is_dir() else set()
        for d in sorted(dest_dir.iterdir()) if dest_dir.is_dir() else []:
            if d.is_dir() and d.name not in shipped and any((d / m).exists() for m in (SKILL_MARK,) + LEGACY_SKILL_MARKS):
                retire.append((d, "%-11s %s  (no longer in dotagents: moved to the backup)" % ("retired", d)))
    config_plan, config_kept = config_changes(args)
    for line in config_kept:
        print("  " + line)
    if not plan and not skill_plan and not config_plan and not retire:
        print("everything is installed and up to date")
        return
    print("would install:" if args.dry_run else "installing:")
    for *_, line in plan + skill_plan + config_plan + retire:
        print("  " + line)
    if args.dry_run:
        return
    for path, _ in retire:  # beside its folder, never inside it (a harness would still load it there)
        backup = path.parent.parent / (".backup-dotagents-" + stamp) / path.parent.name
        backup.mkdir(parents=True, exist_ok=True)
        shutil.move(str(path), str(backup / path.name))
    for src, dest, replace, _ in config_plan:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if replace:  # beside the opencode folder, never inside it (opencode loads commands/*.md)
            backup = dest.parent.parent / (".backup-dotagents-" + stamp) / dest.parent.name
            backup.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dest), str(backup / dest.name))
        shutil.copy2(str(src), str(dest))
    for dest, text, foreign, _ in plan:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if foreign:  # beside the agents folder, never inside it (a harness would load the copy as an agent)
            backup = dest.parent.parent / (".backup-dotagents-" + stamp) / dest.parent.name
            backup.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dest), str(backup / dest.name))
        dest.write_text(text, encoding="utf-8")
    for src, dest, foreign, _ in skill_plan:
        kept = {}
        if dest.exists() or dest.is_symlink():
            if foreign:  # beside the skills folder, never inside it
                backup = dest.parent.parent / (".backup-dotagents-" + stamp) / dest.parent.name
                backup.mkdir(parents=True, exist_ok=True)
                shutil.move(str(dest), str(backup / dest.name))
            else:
                for name in KEEP_ON_REINSTALL:  # local state that is not in the repo
                    if (dest / name).exists():
                        aside = dest.parent / (".keep-%s-%s-%s" % (dest.name, name.strip("."), stamp))
                        shutil.move(str(dest / name), str(aside))
                        kept[name] = aside
                shutil.rmtree(str(dest))
        shutil.copytree(str(src), str(dest))
        for name, aside in kept.items():
            shutil.move(str(aside), str(dest / name))
        (dest / SKILL_MARK).write_text("installed by dotagents build.py; edit the repo copy, not this one\n")
        if (dest / "pyproject.toml").exists() and not os.environ.get("DOTAGENTS_SKIP_VENV"):  # (set by the tests)
            python_env(dest)
    print("done. Backups, if any, are in .backup-dotagents-%s/ beside the folders written to." % stamp)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--install", action="store_true", help="install into the harness folders")
    ap.add_argument("--dry-run", action="store_true", help="with --install: show what would change")
    ap.add_argument("--harness", nargs="+", choices=HARNESSES, default=None,
                    help="install agents only for these harnesses (default: every harness found on this machine)")
    ap.add_argument("--replace-config", action="store_true",
                    help="replace opencode base-config files that differ from opencode/ (yours are backed up)")
    ap.add_argument("--version", action="version", version="dotagents " + VERSION)
    ap.add_argument("--opencode-dir", default="~/.config/opencode")
    ap.add_argument("--claude-dir", default="~/.claude")
    ap.add_argument("--omp-dir", default="~/.omp/agent")
    ap.add_argument("--skills-dir", default="~/.agents/skills")
    args = ap.parse_args(argv)
    files = build()
    agents = sum(1 for _, rel in files if rel.startswith("agents/")) // len(HARNESSES)
    commands = sum(1 for _, rel in files if rel.startswith("commands/")) // len(HARNESSES)
    print("built %d agents and %d commands for %s in build/" % (agents, commands, ", ".join(HARNESSES)))
    if args.install:
        if args.harness is None:
            args.harness = detect_harnesses(args)
            print("harnesses found: %s" % (", ".join(args.harness) or "none (installing the shared skills only; "
                                           "name one with --harness)"))
        install(files, args)


if __name__ == "__main__":
    main()
