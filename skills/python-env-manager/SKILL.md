---
name: python-env-manager
description: |
  Ensures Python tasks are executed in isolated virtual environments. 
  
  Triggers when user mentions:
  - "setup python environment"
  - "install python packages"
  - "create virtual env"
  - "use uv for python"
---

# Python Environment Manager

This skill enforces strict isolation for Python dependencies to prevent global package pollution.

## The Hard Gate
**Do NOT run `pip install` or `python` for tasks requiring external packages unless a virtual environment is active.** If you are about to install a package, you MUST follow the detection and activation workflow below.

## Environment Priority
When managing environments, use the following priority:
1. **`uv`**: Fast, modern manager. Prefer `uv venv` and `uv pip install`.
2. **Existing `.venv`**: If a virtual environment already exists in the workspace, use it.
3. **`venv` (Built-in)**: Fallback to `python3 -m venv .venv`.

## Pre-Flight Workflow

### 1. Detection
Check for the availability of `uv` and existing environments:
```bash
which uv && ls -d .venv
```

### 2. Creation & Activation
Based on the detection, execute the appropriate path:

**Path A: `uv` is available**
```bash
uv venv
source .venv/bin/activate
```

**Path B: No `uv`, but `.venv` exists**
```bash
source .venv/bin/activate
```

**Path C: No `uv`, no existing env**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Installation
Install requirements using the manager corresponding to the activation path:
- If `uv` was used: `uv pip install -r requirements.txt`
- Otherwise: `pip install -r requirements.txt`

## Verification
Verify the environment is active by checking the python path:
```bash
which python
```
The path should point to the `.venv` directory inside the current workspace.

## Common Gotchas
- **Shell Persistence**: Remember that `source` only affects the current shell session. If you are launching new subagents or separate bash calls, ensure the environment is activated in each session or use the absolute path to the venv's python: `.venv/bin/python`.
- **Global Leakage**: If `which python` points to `/usr/bin/python` or `/usr/local/bin/python` after activation, the environment is not active. Stop immediately and raise an issue to the user or coordinating agent.
