#!/usr/bin/env python
"""Vendor a portable, self-contained PHP runtime into vendor/php/<platform>/.

The goal: the shipped game needs NOTHING pre-installed on the player's machine.
We copy a minimal PHP CLI plus only the shared libraries and extensions the
game actually uses, plus (on Windows) the Visual C++ runtime DLLs so it runs
on a clean OS install.

Usage:
    python tools/vendor_php.py            # curated, minimal copy
    python tools/vendor_php.py --full     # copy the whole PHP dir (fallback)
    python tools/vendor_php.py --from DIR  # use a specific PHP install

After vendoring, run  python tools/qa_levels.py  with DD_PHP pointed at the
vendored binary to PROVE the runtime is complete for every level.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLATFORM_KEY = {"win32": "win64", "darwin": "macos", "linux": "linux"}.get(sys.platform, sys.platform)
PHP_EXE = "php.exe" if sys.platform == "win32" else "php"

# Extensions the game's levels rely on (database + security zones). Core
# features (json, filter, ctype, hash, tokenizer, pcre, mbstring-lite) are
# compiled into php8ts and need no separate file.
WANT_EXT = ["pdo_sqlite", "sqlite3", "mbstring", "openssl", "fileinfo"]

# Root shared libraries required by php8ts + the extensions above.
WANT_DLLS = [
    "php8ts.dll", "libsqlite3.dll",
    "libcrypto-3-x64.dll", "libssl-3-x64.dll",  # openssl
]
# Visual C++ runtime — PHP links against it but does not ship it. Bundling
# these lets the game run on a machine without the VC++ redistributable.
VC_RUNTIME = ["vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll"]

MINIMAL_INI = """; Minimal php.ini shipped with Debug Dungeon.
; The game overrides the security-critical settings per run on the command
; line (open_basedir, disable_functions, limits); this file only loads the
; extensions the levels need.
extension_dir = "ext"
extension=pdo_sqlite
extension=sqlite3
extension=mbstring
extension=openssl
extension=fileinfo
memory_limit = 128M
"""


def find_php_install(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        return p if p.is_dir() else p.parent
    exe = shutil.which("php")
    if not exe:
        sys.exit("PHP not found on PATH. Install PHP or pass --from <dir>.")
    return Path(exe).resolve().parent


def copy_windows_minimal(src: Path, dst: Path) -> None:
    (dst / "ext").mkdir(parents=True, exist_ok=True)
    shutil.copy2(src / "php.exe", dst / "php.exe")

    for dll in WANT_DLLS:
        f = src / dll
        if f.exists():
            shutil.copy2(f, dst / dll)
        else:
            print(f"  ! missing root dll: {dll}")

    for ext in WANT_EXT:
        f = src / "ext" / f"php_{ext}.dll"
        if f.exists():
            shutil.copy2(f, dst / "ext" / f"php_{ext}.dll")
        else:
            print(f"  ! missing extension: php_{ext}.dll")

    # VC++ runtime, from the PHP dir if present else from System32
    sys32 = Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32"
    for dll in VC_RUNTIME:
        for cand in (src / dll, sys32 / dll):
            if cand.exists():
                shutil.copy2(cand, dst / dll)
                break
        else:
            print(f"  ! VC runtime not found: {dll} (game may need VC++ redist)")

    (dst / "php.ini").write_text(MINIMAL_INI, encoding="utf-8")


def copy_full(src: Path, dst: Path) -> None:
    """Fallback: copy the whole install minus dev headers / PEAR extras / icu."""
    def ignore(dirpath, names):
        skip = set()
        base = Path(dirpath).name
        if base in ("dev", "extras"):
            return set(names)
        for n in names:
            if n.lower().startswith("icu") and n.lower().endswith(".dll"):
                skip.add(n)  # ~36 MB, only used by intl
        return skip
    shutil.copytree(src, dst, ignore=ignore, dirs_exist_ok=True)
    if sys.platform == "win32":
        (dst / "php.ini").write_text(MINIMAL_INI, encoding="utf-8")


def copy_unix(src: Path, dst: Path) -> None:
    """macOS/Linux: copy the php binary. System package builds usually load
    extensions from a shared path; we copy the binary and rely on its default
    build-in extensions (pdo_sqlite/sqlite3 are commonly compiled in). If a
    level needs a missing extension, use --full or install php-sqlite3."""
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src / PHP_EXE, dst / PHP_EXE)
    os.chmod(dst / PHP_EXE, 0o755)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", default=None, help="PHP install dir")
    ap.add_argument("--full", action="store_true", help="copy the whole install")
    args = ap.parse_args()

    src = find_php_install(args.src)
    dst = ROOT / "vendor" / "php" / PLATFORM_KEY
    print(f"Vendoring PHP\n  from: {src}\n  to:   {dst}\n  mode: "
          f"{'full' if args.full else 'minimal'} ({PLATFORM_KEY})")

    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)

    if args.full:
        copy_full(src, dst)
    elif sys.platform == "win32":
        copy_windows_minimal(src, dst)
    else:
        copy_unix(src, dst)

    # smoke-test the vendored binary
    exe = dst / PHP_EXE
    try:
        out = subprocess.run([str(exe), "-r", "echo PHP_VERSION;"],
                             capture_output=True, text=True, timeout=30)
        ver = out.stdout.strip()
    except Exception as e:  # noqa: BLE001
        ver = ""
        print(f"  ! could not run vendored php: {e}")
    size_mb = sum(f.stat().st_size for f in dst.rglob("*") if f.is_file()) / 1024 / 1024
    if ver:
        print(f"OK: vendored PHP {ver}, {size_mb:.1f} MB at {dst}")
        print("Next: verify completeness ->")
        print(f'  DD_PHP="{exe}" python tools/qa_levels.py')
        return 0
    print("FAILED: vendored PHP did not run. Try --full.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
