# Packaging & Distribution

How to turn the source into installers that **run on any machine with nothing
pre-installed** — the game bundles its own PHP runtime.

## TL;DR

```bash
python tools/build.py
```

Run that once on each OS you want to ship for. It compiles the levels, vendors
a portable PHP, freezes the game with PyInstaller, writes a portable `.zip`,
and (on Windows, if Inno Setup is present) compiles a `setup.exe`.

## Why per-OS builds

PyInstaller and the PHP runtime are **native** — they cannot cross-compile.
To produce all three installers you run the same `tools/build.py` on a Windows
box, a Mac, and a Linux box. The code, level content and build scripts are
identical across platforms; only the produced binary differs.

## What ends up in `dist/`

| Artifact | Platform | Notes |
|---|---|---|
| `DebugDungeon/` (onedir) | all | `DebugDungeon.exe` + `_internal/` (Python, PHP, levels) |
| `DebugDungeon-<plat>-portable.zip` | all | unzip-and-run, no installation, no admin |
| `installer/Output/DebugDungeon-Setup.exe` | Windows | Inno Setup installer w/ shortcuts + uninstaller |
| `DebugDungeon-macos.dmg` | macOS | via `installer/macos_build_dmg.sh` |
| per-user install | Linux | via `installer/linux_install.sh` |

Every artifact contains the vendored PHP under `vendor/php/<platform>/`, so the
player needs **no Python and no PHP** installed.

## The bundled PHP

`tools/vendor_php.py` copies a minimal PHP into `vendor/php/<platform>/`:
- `php.exe` + `php8ts.dll`
- only the extensions the levels use (`pdo_sqlite`, `sqlite3`, `mbstring`,
  `openssl`, `fileinfo`)
- on Windows, the **VC++ runtime DLLs** (`vcruntime140*.dll`, `msvcp140.dll`)
  so it runs on a clean OS with no redistributable installed
- a minimal `php.ini`

Windows minimal vendor is ~36 MB (vs 97 MB for a full install). Use
`--full` if a level ever needs an extension not in the whitelist.

**Completeness is verified, not assumed:** after vendoring, point the QA suite
at the bundled binary and it re-runs all 96 levels through it:

```bash
DD_PHP="vendor/php/win64/php.exe" python tools/qa_levels.py     # bash
$env:DD_PHP="vendor\php\win64\php.exe"; python tools\qa_levels.py  # PowerShell
```

## Runtime PHP discovery

`sandbox/runner.find_php()` resolves PHP in this order:
1. `DD_PHP` environment variable (override / testing)
2. **bundled** PHP — checked under `sys._MEIPASS` (frozen), next to the
   executable, and in the repo `vendor/` (source runs)
3. system `php` on `PATH` (developer convenience)

So the same code works from source, from the portable zip, and from an
installed copy.

## Verifying a build without a display

The frozen exe supports a headless self-test — it finds the bundled PHP, loads
the levels, and runs a real level end-to-end:

```
DebugDungeon.exe --selftest
```

It prints a verdict and writes `%TEMP%/dd_selftest.json` (windowed builds have
no console). Used in CI to prove a build is self-contained.

## Windows installer

```
winget install JRSoftware.InnoSetup      # one-time
python tools/build.py                     # auto-compiles the installer
# or manually:
iscc installer\windows_installer.iss
```

The installer defaults to a per-user install (no admin), offers a desktop
shortcut, and registers an uninstaller. Silent install:

```
DebugDungeon-Setup.exe /VERYSILENT /SUPPRESSMSGBOXES
```

## macOS

```
python tools/build.py            # builds Debug Dungeon.app
bash installer/macos_build_dmg.sh  # -> dist/DebugDungeon-macos.dmg (ad-hoc signed)
```

For public distribution, sign + notarize the `.app` with a Developer ID
instead of the ad-hoc signature.

## Linux

```
python tools/build.py
bash installer/linux_install.sh     # per-user install + menu entry + launcher
bash installer/linux_uninstall.sh   # remove it
```

The portable `.zip` also works everywhere as a no-install fallback. On macOS
and Linux the vendor step copies the system `php` binary; if your distro splits
SQLite into a separate package, install `php-sqlite3` or use `--full`.
