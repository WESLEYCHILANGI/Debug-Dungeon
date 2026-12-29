#!/usr/bin/env bash
# Per-user installer for Debug Dungeon on Linux.
# Installs the PyInstaller build into ~/.local/share, adds a launcher on PATH
# and a desktop-menu entry. No root required. Run AFTER building on Linux:
#     python tools/build.py && bash installer/linux_install.sh
set -euo pipefail

APP="DebugDungeon"
PRETTY="Debug Dungeon"
SRC_DEFAULT="$(cd "$(dirname "$0")/.." && pwd)/dist/$APP"
SRC="${1:-$SRC_DEFAULT}"

if [[ ! -d "$SRC" ]]; then
    echo "Build output not found at: $SRC"
    echo "Run 'python tools/build.py' first (or pass the dist/DebugDungeon path)."
    exit 1
fi

DEST="$HOME/.local/share/$APP"
BIN="$HOME/.local/bin"
APPS="$HOME/.local/share/applications"

echo "Installing $PRETTY -> $DEST"
rm -rf "$DEST"
mkdir -p "$DEST" "$BIN" "$APPS"
cp -r "$SRC/." "$DEST/"
chmod +x "$DEST/$APP" || true

# launcher on PATH
cat > "$BIN/debugdungeon" <<EOF
#!/usr/bin/env bash
exec "$DEST/$APP" "\$@"
EOF
chmod +x "$BIN/debugdungeon"

# desktop-menu entry
cat > "$APPS/debugdungeon.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=$PRETTY
Comment=Learn PHP by fixing broken code
Exec=$DEST/$APP
Terminal=false
Categories=Game;Education;
EOF

update-desktop-database "$APPS" 2>/dev/null || true

echo "Done."
echo "  Launch from your app menu, or run: debugdungeon"
echo "  (ensure ~/.local/bin is on your PATH)"
echo "Uninstall with: bash installer/linux_uninstall.sh"
