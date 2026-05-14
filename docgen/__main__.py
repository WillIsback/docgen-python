"""
docgen-tool: thin PyPI wrapper around the docgen-rs binary.

On first run, downloads the platform-correct binary from
https://github.com/WillIsback/docgen-rs/releases and caches it at:
  - Unix:    ~/.local/share/docgen/bin/docgen
  - Windows: %APPDATA%/docgen/bin/docgen.exe

Set DOCGEN_VERSION=v0.3.1 to pin a specific release tag (default: latest).
"""

from __future__ import annotations

import os
import platform
import stat
import sys
import urllib.request
from pathlib import Path

# ---------------------------------------------------------------------------
# Platform map: (system, machine) -> GitHub release asset filename
# ---------------------------------------------------------------------------
_PLATFORM_MAP: dict[str, str] = {
    "Linux-x86_64":   "docgen-linux-amd64",
    "Linux-aarch64":  "docgen-linux-arm64",
    "Darwin-x86_64":  "docgen-macos-amd64",
    "Darwin-arm64":   "docgen-macos-arm64",
    "Windows-AMD64":  "docgen-windows-amd64.exe",
}

_GITHUB_REPO = "WillIsback/docgen-rs"


def detect_platform_asset() -> str:
    """Return the GitHub release asset filename for the current OS/arch.

    Raises SystemExit(1) on unsupported platforms.
    """
    system = platform.system()
    machine = platform.machine()
    key = f"{system}-{machine}"
    asset = _PLATFORM_MAP.get(key)
    if asset is None:
        print(
            f"docgen-tool: unsupported platform '{key}'.\n"
            f"Supported: {', '.join(_PLATFORM_MAP.keys())}",
            file=sys.stderr,
        )
        sys.exit(1)
    return asset


def get_cache_dir() -> Path:
    """Return the directory where the docgen binary is cached.

    - Windows: %APPDATA%/docgen/bin
    - Unix:    ~/.local/share/docgen/bin
    """
    if platform.system() == "Windows":
        appdata = os.environ.get("APPDATA", "")
        return Path(appdata) / "docgen" / "bin"
    return Path.home() / ".local" / "share" / "docgen" / "bin"


def get_binary_path() -> Path:
    """Return the full path to the cached docgen binary."""
    cache_dir = get_cache_dir()
    if platform.system() == "Windows":
        return cache_dir / "docgen.exe"
    return cache_dir / "docgen"


def build_download_url(asset: str) -> str:
    """Build the GitHub Releases download URL for *asset*.

    Respects the DOCGEN_VERSION environment variable.
    Default: latest release.
    """
    version = os.environ.get("DOCGEN_VERSION", "").strip()
    if version:
        return (
            f"https://github.com/{_GITHUB_REPO}/releases/download/{version}/{asset}"
        )
    return (
        f"https://github.com/{_GITHUB_REPO}/releases/latest/download/{asset}"
    )


def _download_binary(url: str, dest: Path) -> None:
    """Download *url* to *dest*, printing progress to stderr."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    print(f"docgen-tool: downloading {url} ...", file=sys.stderr)
    try:
        urllib.request.urlretrieve(url, tmp)
    except Exception as exc:  # noqa: BLE001
        tmp.unlink(missing_ok=True)
        print(f"docgen-tool: download failed: {exc}", file=sys.stderr)
        sys.exit(1)
    tmp.replace(dest)
    if platform.system() != "Windows":
        dest.chmod(dest.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print(f"docgen-tool: binary cached at {dest}", file=sys.stderr)


def main() -> None:
    """Entry point: ensure binary is cached, then exec-replace with it."""
    asset = detect_platform_asset()
    binary = get_binary_path()

    if not binary.exists():
        url = build_download_url(asset)
        _download_binary(url, binary)

    # Replace the current process with the binary, passing all CLI args.
    os.execv(str(binary), [str(binary)] + sys.argv[1:])


if __name__ == "__main__":
    main()
