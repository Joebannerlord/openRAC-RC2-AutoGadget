#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fetch the pinned Contextual Wrench and Fire plugin used by the offline test."""

import argparse
import hashlib
import io
import os
from pathlib import Path
import urllib.request
from zipfile import ZipFile

RELEASE_URL = "https://github.com/Joebannerlord/openRAC-RC2-contextual-wrench-throw/releases/download"
VERSION = "0.1.4"
ARCHIVES = {
    "windows-x86_64": (
        "rac2_contextual_wrench_014.dll",
        "6d1a4cc54010360da481ce11e3a01c13e3bd14eaf7ef2fd7efc9bfbc84795ba4",
    ),
    "linux-x86_64": (
        "rac2_contextual_wrench_014.so",
        "7938e892c97a255afc60fcba81ac3993ebf418623452bd81483adb750e20f441",
    ),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=[*ARCHIVES, "macos-x86_64", "macos-arm64", "android-arm64"])
    platform = parser.parse_args().platform
    local = os.environ.get("WRENCH_TEST_PLUGIN")
    if local:
        path = Path(local).expanduser().resolve()
        if not path.is_file():
            raise SystemExit(f"WRENCH_TEST_PLUGIN is not a file: {path}")
        print(path)
        return
    if platform not in ARCHIVES:
        raise SystemExit("Set WRENCH_TEST_PLUGIN to a locally built matching plugin for this platform")
    library, sha256 = ARCHIVES[platform]
    archive_name = f"rac2-contextual-wrench-{VERSION}-{platform}.zip"
    dest = Path(__file__).resolve().parents[1] / ".test-deps" / platform / library
    with urllib.request.urlopen(f"{RELEASE_URL}/v{VERSION}/{archive_name}", timeout=60) as response:
        archive = response.read()
    if hashlib.sha256(archive).hexdigest() != sha256:
        raise SystemExit("Contextual Wrench and Fire archive did not match the pinned SHA-256")
    with ZipFile(io.BytesIO(archive)) as package:
        plugin = package.read(f"lib/{platform}/{library}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(plugin)
    print(dest)


if __name__ == "__main__":
    main()
