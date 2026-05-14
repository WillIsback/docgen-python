# tests/test_platform.py
"""Unit tests for platform detection and cache path logic in docgen.__main__."""

import sys
import os
from pathlib import Path
from unittest import mock
import pytest

# ---------------------------------------------------------------------------
# Helpers: patch platform.system() + platform.machine() to simulate environments
# ---------------------------------------------------------------------------

def _import_main():
    """Import docgen.__main__ fresh (handles reload between tests)."""
    import importlib
    import docgen.__main__
    return importlib.reload(docgen.__main__)


# ---------------------------------------------------------------------------
# Platform map tests
# ---------------------------------------------------------------------------

PLATFORM_CASES = [
    ("Linux",   "x86_64",  "docgen-linux-amd64"),
    ("Linux",   "aarch64", "docgen-linux-arm64"),
    ("Darwin",  "x86_64",  "docgen-macos-amd64"),
    ("Darwin",  "arm64",   "docgen-macos-arm64"),
    ("Windows", "AMD64",   "docgen-windows-amd64.exe"),
]


@pytest.mark.parametrize("system,machine,expected_asset", PLATFORM_CASES)
def test_detect_platform_asset(system, machine, expected_asset):
    with mock.patch("platform.system", return_value=system), \
         mock.patch("platform.machine", return_value=machine):
        m = _import_main()
        assert m.detect_platform_asset() == expected_asset


def test_detect_platform_asset_unknown_raises():
    with mock.patch("platform.system", return_value="FreeBSD"), \
         mock.patch("platform.machine", return_value="x86_64"):
        m = _import_main()
        with pytest.raises(SystemExit) as exc_info:
            m.detect_platform_asset()
        assert exc_info.value.code != 0


# ---------------------------------------------------------------------------
# Cache dir tests
# ---------------------------------------------------------------------------

def test_cache_dir_unix():
    with mock.patch("platform.system", return_value="Linux"), \
         mock.patch("platform.machine", return_value="x86_64"):
        m = _import_main()
        result = m.get_cache_dir()
        assert result == Path.home() / ".local" / "share" / "docgen" / "bin"


def test_cache_dir_windows():
    fake_appdata = "/fake/AppData/Roaming"
    with mock.patch("platform.system", return_value="Windows"), \
         mock.patch("platform.machine", return_value="AMD64"), \
         mock.patch.dict(os.environ, {"APPDATA": fake_appdata}):
        m = _import_main()
        result = m.get_cache_dir()
        assert result == Path(fake_appdata) / "docgen" / "bin"


# ---------------------------------------------------------------------------
# Binary path test
# ---------------------------------------------------------------------------

def test_binary_path_unix():
    with mock.patch("platform.system", return_value="Linux"), \
         mock.patch("platform.machine", return_value="x86_64"):
        m = _import_main()
        result = m.get_binary_path()
        expected = Path.home() / ".local" / "share" / "docgen" / "bin" / "docgen"
        assert result == expected


def test_binary_path_windows():
    fake_appdata = "/fake/AppData/Roaming"
    with mock.patch("platform.system", return_value="Windows"), \
         mock.patch("platform.machine", return_value="AMD64"), \
         mock.patch.dict(os.environ, {"APPDATA": fake_appdata}):
        m = _import_main()
        result = m.get_binary_path()
        expected = Path(fake_appdata) / "docgen" / "bin" / "docgen.exe"
        assert result == expected


# ---------------------------------------------------------------------------
# Download URL test
# ---------------------------------------------------------------------------

def test_download_url_latest():
    with mock.patch("platform.system", return_value="Linux"), \
         mock.patch("platform.machine", return_value="x86_64"), \
         mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop("DOCGEN_VERSION", None)
        m = _import_main()
        url = m.build_download_url("docgen-linux-amd64")
        assert url == (
            "https://github.com/WillIsback/docgen-rs/releases/latest/download/"
            "docgen-linux-amd64"
        )


def test_download_url_pinned_version():
    with mock.patch("platform.system", return_value="Linux"), \
         mock.patch("platform.machine", return_value="x86_64"), \
         mock.patch.dict(os.environ, {"DOCGEN_VERSION": "v0.3.1"}):
        m = _import_main()
        url = m.build_download_url("docgen-linux-amd64")
        assert url == (
            "https://github.com/WillIsback/docgen-rs/releases/download/v0.3.1/"
            "docgen-linux-amd64"
        )
