---
name: tectonic-latex
description: |
  Handles LaTeX document compilation and management using Tectonic.
  
  Triggers when user mentions:
  - "compile latex"
  - "run tectonic"
  - "generate PDF from tex"
---

## Quick Usage (Already Configured)

### First-Time Setup
If Tectonic is not installed on your system, run the setup script to download a portable binary:
```bash
./scripts/setup.sh
```

### Compile a Document
To compile a main `.tex` file into a PDF:
```bash
./scripts/compile.sh main.tex
```
Alternatively, if you have Tectonic in your PATH:
```bash
tectonic main.tex
```

### Compile with a specific output name
```bash
tectonic -o document.pdf main.tex
```

### Clean build artifacts
Tectonic manages its own cache, but you can remove the generated PDF:
```bash
rm *.pdf
```

## Common Gotchas

- **Tectonic Installation**: This skill assumes `tectonic` is installed and available in the system PATH.
- **Missing Packages**: Tectonic downloads LaTeX packages on the fly. If you're offline, compilation will fail for new packages.
- **Main File**: Ensure the primary `.tex` file is specified; Tectonic will follow `\include` and `\input` automatically.

## First-Time Setup (If Not Configured)

1. Install Tectonic:
   - macOS: `brew install tectonic`
   - Linux/Windows: Follow instructions at [tectonic-typesetting.github.io](https://tectonic-typesetting.github.io/)
2. Verify installation:
   ```bash
   tectonic --version
   ```
