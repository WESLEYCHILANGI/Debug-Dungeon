#!/usr/bin/env bash
# Remove a per-user Debug Dungeon install created by linux_install.sh.
set -euo pipefail
rm -rf "$HOME/.local/share/DebugDungeon"
rm -f  "$HOME/.local/bin/debugdungeon"
rm -f  "$HOME/.local/share/applications/debugdungeon.desktop"
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
echo "Debug Dungeon removed. (Save data in ~/.debugdungeon was left intact.)"
