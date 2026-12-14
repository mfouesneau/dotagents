# Python Environment Manager Skill

A specialized OpenCode skill for managing Python virtual environments with a strict priority on speed and isolation.

## Overview
This skill provides a standardized workflow for agents to handle Python dependencies without polluting the global system environment. It implements a tiered priority system for environment managers.

## Priority Order
1. **UV** (`uv`): The preferred high-performance manager.
2. **Virtualenv** (`.venv`): The standard local isolation folder.
3. **Built-in Venv** (`python3 -m venv`): The universal fallback.

## Workflow
1. **Detect**: Check for `uv` and existing `.venv`.
2. **Isolate**: Create or activate the environment based on the highest available priority.
3. **Install**: Use the corresponding install command (`uv pip` vs `pip`).
4. **Verify**: Confirm the python binary is located within the workspace.

## Usage
This skill is automatically triggered by the agent when Python dependencies are requested or when setting up a Python-based project.
