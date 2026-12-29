#!/usr/bin/env python
"""One-command, cross-platform build for Debug Dungeon.

Runs on Windows, macOS and Linux. Each platform produces its OWN native
artifact (PyInstaller cannot cross-compile), so run this on each target OS to
get the full set of installers.

Steps:
  1. ensure the level content is compiled
  2. vendor a portable PHP (unless one is already present)
  3. run PyInstaller to build dist/DebugDungeon/
  4. package a universal portable .zip
  5. print the platform-specific installer command

Usage:
    python tools/build.py                # full build
    python tools/build.py --skip-vendor  # reuse existing vendor/php
    python tools/build.py --full-php     # vendor the whole PHP install
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLATFORM_KEY = {"win32": "win64", "darwin": "macos", "linux": "linux"}.get(sys.platform, sys.platform)
PHP_EXE = "php.exe" if sys.platform == "win32" else "php"
DIST = ROOT / "dist"
APP_NAME = "DebugDungeon"


def run(cmd: list[str], **kw) -> None:
    print(f"\n$ {' '.join(str(c) for c in cmd)}")
    subprocess.run(cmd, check=True, **kw)


def step_content() -> None:
    print("\n=== [1/5] Compiling level content ===")
    run([sys.executable, str(ROOT / "tools" / "build_content.py")])


def step_vendor(skip: bool, full: bool) -> None:
    print("\n=== [2/5] Vendoring portable PHP ===")
    vendor = ROOT / "vendor" / "php" / PLATFORM_KEY / PHP_EXE
    if skip and vendor.exists():
        print(f"  reusing {vendor}")
        return
    cmd = [sys.executable, str(ROOT / "tools" / "vendor_php.py")]
    if full:
        cmd.append("--full")
    try:
        run(cmd)
    except subprocess.CalledProcessError:
        print("  ! PHP vendoring failed — the build will fall back to system PHP.")


def step_pyinstaller() -> None:
    print("\n=== [3/5] Running PyInstaller ===")
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        run([sys.executable, "-m", "pip", "install", "--user", "pyinstaller"])
    if DIST.exists():
        shutil.rmtree(DIST, ignore_errors=True)
    run([sys.executable, "-m", "PyInstaller", str(ROOT / "debugdungeon.spec"),
         "--noconfirm", "--clean"])


def step_zip() -> Path:
    print("\n=== [4/5] Packaging portable zip ===")
    app_dir = DIST / APP_NAME
    if not app_dir.exists():
        # macOS may only produce the .app
        app_dir = next(DIST.glob("*.app"), app_dir)
    out = DIST / f"DebugDungeon-{PLATFORM_KEY}-portable.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in app_dir.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(DIST))
    size = out.stat().st_size / 1024 / 1024
    print(f"  wrote {out.name} ({size:.1f} MB)")
    return out


def _find_iscc() -> str | None:
    exe = shutil.which("iscc")
    if exe:
        return exe
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"),
                 os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
        if not base:
            continue
        cand = Path(base) / "Inno Setup 6" / "ISCC.exe"
        if cand.exists():
            return str(cand)
    return None


def step_installer_hint() -> None:
    print("\n=== [5/5] Native installer ===")
    if sys.platform == "win32":
        iss = ROOT / "installer" / "windows_installer.iss"
        iscc = _find_iscc()
        if iscc:
            print(f"  Inno Setup found — compiling installer...")
            try:
                run([iscc, str(iss)])
                out = ROOT / "installer" / "Output" / "DebugDungeon-Setup.exe"
                if out.exists():
                    print(f"  installer: {out} ({out.stat().st_size/1024/1024:.1f} MB)")
            except subprocess.CalledProcessError:
                print("  ! ISCC failed — ship the portable .zip instead.")
        else:
            print("  Inno Setup not installed — install it to build a setup.exe:")
            print("    winget install JRSoftware.InnoSetup")
            print(f'    iscc "{iss}"')
            print("  (or just ship the portable .zip — it needs no installation)")
    elif sys.platform == "darwin":
        print("  macOS: create a DMG from the .app:")
        print(f'    hdiutil create -volname "Debug Dungeon" -srcfolder '
              f'"{DIST}/Debug Dungeon.app" -ov -format UDZO '
              f'"{DIST}/DebugDungeon-macos.dmg"')
    else:
        print("  Linux: install for the current user with:")
        print(f'    bash "{ROOT}/installer/linux_install.sh"')
        print("  (or ship the portable .zip / build an AppImage)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-vendor", action="store_true")
    ap.add_argument("--full-php", action="store_true")
    args = ap.parse_args()

    os.chdir(ROOT)
    print(f"Building Debug Dungeon for {PLATFORM_KEY} ({sys.platform})")
    step_content()
    step_vendor(args.skip_vendor, args.full_php)
    step_pyinstaller()
    zip_path = step_zip()
    step_installer_hint()

    print(f"\nDONE. Artifacts in {DIST}\\")
    print(f"  - {APP_NAME}/            (run {APP_NAME}{'.exe' if sys.platform=='win32' else ''})")
    print(f"  - {zip_path.name}   (universal portable build)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
