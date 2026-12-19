#!/usr/bin/env python3
"""Check that the fork patches still apply on the current submodule sources.

Run it after an upstream sync: a patch that no longer applies breaks the build
(BuildHevTunTask applies the hevtun patches before compiling).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# fork_edits/patches/<name> -> (submodule source, upstream patch directory applied first)
TARGETS = {
    "hevtun": (
        ROOT / "hevtun/src/main/jni/hev-socks5-tunnel",
        ROOT / "hevtun/src/main/patches",
    ),
}


def apply(patch: Path, directory: Path) -> None:
    subprocess.run(
        [
            "git",
            "apply",
            "--no-index",
            f"--directory={directory.name}",
            str(patch),
        ],
        cwd=directory.parent,
        check=True,
    )


def verify(name: str, source: Path, upstream_patches: Path, fork_patches: Path) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp) / "patched-source"
        shutil.copytree(source, staged, ignore=shutil.ignore_patterns(".git"))
        overlay = upstream_patches / "src"
        if overlay.is_dir():
            shutil.copytree(overlay, staged / "src", dirs_exist_ok=True)
        patches = sorted(upstream_patches.glob("*.patch")) + sorted(fork_patches.glob("*.patch"))
        for patch in patches:
            try:
                apply(patch, staged)
            except subprocess.CalledProcessError:
                print(f"FAIL {name}: {patch} does not apply")
                return False
            print(f"ok   {name}: {patch.name}")
    return True


def main() -> int:
    failed = False
    for name, (source, upstream_patches) in TARGETS.items():
        fork_patches = ROOT / "fork_edits/patches" / name
        if not fork_patches.is_dir():
            continue
        failed |= not verify(name, source, upstream_patches, fork_patches)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
