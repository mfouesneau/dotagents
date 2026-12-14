# Tectonic LaTeX Skill

A portable OpenCode skill for compiling LaTeX documents using [Tectonic](https://tectonic-typesetting.github.io/). 

Tectonic is a modern LaTeX engine that automates package installation and provides a simplified compilation workflow.

## Features

- **Zero-Config Setup**: Automatically detects OS and Architecture to download the correct portable binary.
- **Seamless Installation**: If Tectonic is not found in the system PATH, the skill installs a local binary upon the first compilation attempt.
- **Portable**: The binary is contained within the skill's `bin/` directory, making it easy to move across environments.

## Installation

To use this skill in an OpenCode environment:
1. Copy the `tectonic-latex` folder into your `.opencode/skills/` directory.
2. Ensure the scripts in `scripts/` are executable:
   ```bash
   chmod +x .opencode/skills/tectonic-latex/scripts/*.sh
   ```

## Usage

### Compiling a Document
The easiest way to compile is using the provided wrapper script:
```bash
./.opencode/skills/tectonic-latex/scripts/compile.sh your_file.tex
```
*Note: On the first run, if Tectonic is not installed on your system, the script will automatically download the portable binary.*

### Manual Setup
If you prefer to pre-install the binary without waiting for the first compilation:
```bash
./.opencode/skills/tectonic-latex/scripts/setup.sh
```

### Cleaning Artifacts
To remove generated PDF files:
```bash
./.opencode/skills/tectonic-latex/scripts/clean.sh
```

## Structure

- `SKILL.md`: Skill definition and trigger phrases for OpenCode agents.
- `bin/`: Local storage for the downloaded Tectonic binary.
- `scripts/`:
  - `setup.sh`: Handles OS detection and binary download.
  - `compile.sh`: The main entry point for document compilation.
  - `clean.sh`: Cleanup utility for PDFs.
