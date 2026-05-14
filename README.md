# docgen-tool

PyPI wrapper for [`docgen-rs`](https://github.com/WillIsback/docgen-rs) — generate docstrings for Python and TypeScript files via a local vLLM server.

## Install

```bash
pip install docgen-tool
# or
uv add docgen-tool
```

## Usage

```bash
# Generate docstrings for all Python files in the current repo
docgen --path .

# Target a specific file
docgen --path src/my_module.py

# Pin a specific docgen-rs release
DOCGEN_VERSION=v0.3.1 docgen --path .
```

On first run, `docgen-tool` automatically downloads the correct pre-compiled binary for your OS and CPU from
[docgen-rs GitHub Releases](https://github.com/WillIsback/docgen-rs/releases) and caches it at:

- **Linux / macOS:** `~/.local/share/docgen/bin/docgen`
- **Windows:** `%APPDATA%\docgen\bin\docgen.exe`

Subsequent invocations use the cached binary with no network access.

## Supported platforms

| OS      | Architecture |
|---------|-------------|
| Linux   | x86\_64 (amd64) |
| Linux   | aarch64 (arm64) |
| macOS   | arm64 (Apple Silicon) |
| macOS   | x86\_64 (Intel) |
| Windows | x86\_64 (AMD64) |

## Requirements

- Python ≥ 3.9
- A running [vLLM](https://github.com/vllm-project/vllm) server (see [docgen-rs docs](https://github.com/WillIsback/docgen-rs#readme) for setup)

## License

MIT
