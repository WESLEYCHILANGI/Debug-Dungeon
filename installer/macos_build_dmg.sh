#!/usr/bin/env bash
# Package the macOS build into a drag-to-Applications DMG.
# Run AFTER building on macOS:  python tools/build.py && bash installer/macos_build_dmg.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$ROOT/dist/Debug Dungeon.app"
DMG="$ROOT/dist/DebugDungeon-macos.dmg"

if [[ ! -d "$APP" ]]; then
    echo "App bundle not found at: $APP"
    echo "Run 'python tools/build.py' on macOS first."
    exit 1
fi

# Ad-hoc codesign so Gatekeeper lets it launch locally without an Apple cert.
# For public distribution, sign + notarize with a Developer ID instead.
codesign --force --deep --sign - "$APP" 2>/dev/null || \
    echo "  (codesign unavailable — users may need right-click > Open the first time)"

rm -f "$DMG"
STAGE="$(mktemp -d)"
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
hdiutil create -volname "Debug Dungeon" -srcfolder "$STAGE" -ov -format UDZO "$DMG"
rm -rf "$STAGE"

echo "Done: $DMG"
echo "Users drag Debug Dungeon into Applications. It bundles PHP — nothing else to install."
