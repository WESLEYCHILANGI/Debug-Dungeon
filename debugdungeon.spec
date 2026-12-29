# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Debug Dungeon: The ElePHPant's Quest.

Bundles the game code, all level content, and the vendored PHP runtime into a
single self-contained folder (onedir). Build with:

    python -m PyInstaller debugdungeon.spec --noconfirm

or, preferably, via the orchestrator:  python tools/build.py
"""

import sys
from pathlib import Path

ROOT = Path(SPECPATH)
PLATFORM_KEY = {"win32": "win64", "darwin": "macos", "linux": "linux"}.get(sys.platform, sys.platform)

# Ship level JSON + the vendored PHP as data, preserving relative paths so the
# runtime finds them exactly where find_php()/load_levels() look.
datas = [
    (str(ROOT / "content"), "content"),
    # harness.php is a data file, not a Python module — bundle it next to the
    # sandbox package so runner.py finds it when frozen.
    (str(ROOT / "src" / "debugdungeon" / "sandbox" / "harness.php"),
     "debugdungeon/sandbox"),
]
vendor_php = ROOT / "vendor" / "php" / PLATFORM_KEY
if vendor_php.exists():
    datas.append((str(vendor_php), f"vendor/php/{PLATFORM_KEY}"))
else:
    print(f"WARNING: no vendored PHP at {vendor_php} — the build will rely on "
          f"the player's system PHP. Run tools/vendor_php.py first.")

block_cipher = None

a = Analysis(
    [str(ROOT / "run_game.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "debugdungeon.scenes.title",
        "debugdungeon.scenes.zonemap",
        "debugdungeon.scenes.world",
        "debugdungeon.scenes.editor",
        "debugdungeon.scenes.oracle",
        "debugdungeon.scenes.victory",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["pytest", "tkinter", "numpy", "PIL"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="DebugDungeon",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,          # windowed game, no terminal
    disable_windowed_traceback=False,
    icon=str(ROOT / "assets" / "icon.ico") if (ROOT / "assets" / "icon.ico").exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="DebugDungeon",
)

# macOS: also produce a .app bundle
if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="Debug Dungeon.app",
        icon=str(ROOT / "assets" / "icon.icns") if (ROOT / "assets" / "icon.icns").exists() else None,
        bundle_identifier="com.debugdungeon.elephpant",
        info_plist={"NSHighResolutionCapable": True},
    )
