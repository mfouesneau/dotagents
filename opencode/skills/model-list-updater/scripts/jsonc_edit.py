"""Read and edit JSONC (JSON with // and /* */ comments and trailing commas) without losing the comments.

    loads(text)                     -> the parsed value
    set_value(text, path, value)    -> text with the value at path (a list of keys) replaced or added;
                                       everything else, comments and layout included, is left as it was

Standard library only.
"""

import json
import re

_BARE = re.compile(r'[^\s{}\[\]:,/"]+')


def _tokens(text):
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c in " \t\r\n﻿":
            i += 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            if j < 0:
                raise ValueError("unclosed /* comment at character %d" % i)
            i = j + 2
        elif c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            if j >= n:
                raise ValueError("unclosed string at character %d" % i)
            out.append(("s", i, j + 1))
            i = j + 1
        elif c in "{}[]:,":
            out.append((c, i, i + 1))
            i += 1
        else:
            m = _BARE.match(text, i)
            if not m:
                raise ValueError("unexpected %r at character %d" % (c, i))
            out.append(("v", i, m.end()))
            i = m.end()
    return out


def loads(text):
    """Parse JSONC: comments and trailing commas are dropped, then json.loads."""
    toks = _tokens(text)
    keep = [t for k, t in enumerate(toks)
            if not (t[0] == "," and k + 1 < len(toks) and toks[k + 1][0] in "}]")]
    return json.loads(" ".join(text[s:e] for _, s, e in keep))


def _parse(text, toks, k):
    kind, start, end = toks[k]
    if kind == "{":
        members, k = [], k + 1
        while toks[k][0] != "}":
            _, ks, ke = toks[k]
            if toks[k + 1][0] != ":":
                raise ValueError("expected ':' at character %d" % toks[k + 1][1])
            node, k = _parse(text, toks, k + 2)
            members.append((json.loads(text[ks:ke]), ks, node))
            if toks[k][0] == ",":
                k += 1
        return {"obj": True, "s": start, "e": toks[k][2], "close": toks[k][1], "m": members}, k + 1
    if kind == "[":
        k += 1
        while toks[k][0] != "]":
            _, k = _parse(text, toks, k)
            if toks[k][0] == ",":
                k += 1
        return {"obj": False, "s": start, "e": toks[k][2]}, k + 1
    return {"obj": False, "s": start, "e": end}, k + 1


def _indent(text, pos):
    line = text.rfind("\n", 0, pos) + 1
    return re.match(r"[ \t]*", text[line:]).group(0)


def _dump(value, indent):
    return json.dumps(value, indent=2, ensure_ascii=False).replace("\n", "\n" + indent)


def set_value(text, path, value):
    """Return text with the value at path replaced (or added, with any missing parent objects)."""
    toks = _tokens(text)
    node, _ = _parse(text, toks, 0)
    for depth, key in enumerate(path):
        if not node["obj"]:
            raise ValueError("%s is not an object" % ".".join(path[:depth]))
        found = [m for m in node["m"] if m[0] == key]
        if not found:
            for missing in reversed(path[depth + 1:]):
                value = {missing: value}
            return _insert(text, node, key, value)
        node = found[-1][2]
    return text[:node["s"]] + _dump(value, _indent(text, node["s"])) + text[node["e"]:]


def _insert(text, obj, key, value):
    if obj["m"]:
        _, key_start, last = obj["m"][-1]
        ind = _indent(text, key_start)
        member = ",\n%s%s: %s" % (ind, json.dumps(key), _dump(value, ind))
        return text[:last["e"]] + member + text[last["e"]:]
    outer = _indent(text, obj["s"])
    ind = outer + "  "
    member = "\n%s%s: %s\n%s" % (ind, json.dumps(key), _dump(value, ind), outer)
    before = text[:obj["close"]]
    before = before[:obj["s"] + 1] if not before[obj["s"] + 1:].strip() else before.rstrip()
    return before + member + text[obj["close"]:]
