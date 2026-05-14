# docgen-tool

PyPI wrapper for [docgen-rs](https://github.com/WillIsback/docgen-rs) — a CLI that generates and inserts mkdocs/tsdoc docstrings into Python and TypeScript files using a local vLLM server (no cloud required).

On first run, `docgen-tool` automatically downloads the correct pre-compiled binary for your OS and CPU from [docgen-rs GitHub Releases](https://github.com/WillIsback/docgen-rs/releases) and caches it locally. Subsequent invocations use the cached binary with no network access.

Binary cache location:
- **Linux / macOS:** `~/.local/share/docgen/bin/docgen`
- **Windows:** `%APPDATA%\docgen\bin\docgen.exe`

---

## Installation

```bash
pip install docgen-tool
# or
uv add docgen-tool
```

### Global install (use from anywhere)

```bash
uv tool install docgen-tool
```

Then run from any directory:

```bash
docgen src/ --recursive
```

---

## Supported platforms

| OS | Architecture |
|---|---|
| Linux | x86_64 (amd64) |
| Linux | aarch64 (arm64) |
| macOS | arm64 (Apple Silicon) |
| macOS | x86_64 (Intel) |
| Windows | x86_64 (AMD64) |

---

## Prerequisites

- Python ≥ 3.9
- A running [vLLM](https://github.com/vllm-project/vllm) server accessible from your machine. See [docgen-rs](https://github.com/WillIsback/docgen-rs#prerequisites) for setup details.

---

## Configuration

`docgen` loads `.env` files in two layers (project overrides global):

### Global config

```bash
mkdir -p ~/.config/docgen
cat > ~/.config/docgen/.env <<EOF
VLLM_BASE_URL=http://<your-host>:30000/v1
BATCH_SIZE=4
EOF
```

### Project-level config

Create a `.env` at the root of your project:

```
VLLM_BASE_URL=http://<your-host>:30000/v1
BATCH_SIZE=4
```

### Environment variables

| Variable | Default | Description |
|---|---|---|
| `VLLM_BASE_URL` | `http://localhost:30000/v1` | vLLM server base URL |
| `BATCH_SIZE` | `4` | Max concurrent LLM requests |
| `VLLM_MODEL` | _(auto)_ | Override model ID; auto-detected from `/v1/models` if unset |

---

## Usage

```bash
# Single file
docgen path/to/my_module.py

# Flat folder (top-level files only)
docgen src/

# Recurse into subdirectories
docgen src/ --recursive

# Regenerate existing docstrings
docgen src/ --force

# Explicit format override
docgen src/ --format mkdocs
```

## Options

| Flag | Default | Description |
|---|---|---|
| `target` | — | File or folder to process (required) |
| `--format` | auto | Docstring format: `mkdocs` (Python) or `tsdoc` (TypeScript/TSX) |
| `--recursive` / `-r` | off | Recurse into subdirectories when target is a folder |
| `--force` | off | Regenerate docstrings even if they already exist |

## Format auto-detection

| Extension | Default format |
|---|---|
| `.py` | `mkdocs` |
| `.ts`, `.tsx` | `tsdoc` |

---

## Pinning a binary version

```bash
DOCGEN_VERSION=v0.3.1 docgen src/
```

The value must match a tag in [docgen-rs releases](https://github.com/WillIsback/docgen-rs/releases) exactly.

---

For full core documentation see [docgen-rs](https://github.com/WillIsback/docgen-rs).

## License

MIT
