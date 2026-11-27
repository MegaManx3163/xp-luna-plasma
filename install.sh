#!/usr/bin/env bash
# XP Luna for KDE Plasma 6: build the themes and install them for the current user.
#
#   ./install.sh --iso ~/winxp.iso --apply           first install: extract, build, install, switch
#   ./install.sh --apply olive                       switch to another colour variant
#   ./install.sh --apply --layout                    also replace your panels with the XP taskbar
#   ./install.sh --login-screen                      also install the XP login screen (uses sudo)
#   ./install.sh                                     rebuild + reinstall files only (no settings change)
#
# Options
#   --iso PATH        Windows XP install disc image to take the original artwork from (needed once)
#   --apply [VARIANT] switch the desktop to VARIANT: blue (default), olive or silver
#   --layout          with --apply: replace the current panels with the XP taskbar + Start menu
#   --login-screen    install the XP "Welcome" login screen for SDDM (system-wide, asks for sudo)
#   -h, --help        show this help
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

ISO="" APPLY=0 VAR=blue LAYOUT=0 SDDM=0
while [ $# -gt 0 ]; do
  case "$1" in
    --iso) ISO="${2:?--iso needs a path}"; shift 2 ;;
    --apply) APPLY=1; shift; case "${1:-}" in blue|olive|silver) VAR="$1"; shift ;; esac ;;
    --layout) LAYOUT=1; shift ;;
    --login-screen) SDDM=1; shift ;;
    -h|--help) sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown option: $1 (see --help)" >&2; exit 1 ;;
  esac
done

# ------------------------------------------------------------------ requirements
QDBUS="$(command -v qdbus6 || command -v qdbus-qt6 || command -v qdbus || true)"
missing=()
need() { command -v "$1" >/dev/null 2>&1 || missing+=("$2"); }
need python3 "python3"
need kwriteconfig6 "kconfig (kwriteconfig6)"
need plasma-apply-colorscheme "plasma-workspace"
need rsvg-convert "librsvg2-bin / librsvg2-tools / librsvg"
need fc-cache "fontconfig"
[ -n "$QDBUS" ] || missing+=("qdbus6 (qt6-tools)")
python3 -c "import PIL" 2>/dev/null || missing+=("python3-pil / python3-pillow")
if [ -n "$ISO" ] || [ -d iso-extract ]; then
  command -v 7z >/dev/null || command -v 7zz >/dev/null || command -v 7za >/dev/null || missing+=("7zip / p7zip")
  need cabextract "cabextract"
  need wrestool "icoutils"
  need xcursorgen "xcursorgen (x11-apps / xorg-xcursorgen)"
fi
if ! compgen -G "/usr/lib*/qt6/plugins/styles/libkvantum.so" >/dev/null && \
   ! compgen -G "/usr/lib/*/qt6/plugins/styles/libkvantum.so" >/dev/null; then
  missing+=("Kvantum for Qt 6 (qt6-style-kvantum / kvantum / kvantum-qt6)")
fi
if [ ${#missing[@]} -gt 0 ]; then
  echo "Missing requirements:" >&2
  printf '  - %s\n' "${missing[@]}" >&2
  echo "Install them with your package manager (see README.md) and run again." >&2
  exit 1
fi
python3 -c "from PyQt6 import QtQuick" 2>/dev/null || \
  echo "note: python3-pyqt6 (QtQuick) not found; the XP lock-screen background will be skipped"

# ------------------------------------------------------------------ extract + build
if [ -n "$ISO" ]; then
  python3 extract_iso.py "$ISO"
elif [ ! -d iso-extract ]; then
  echo "note: no Windows XP disc given (--iso); building the drawn approximation without XP artwork"
fi
echo "Building ..."
python3 build.py >/dev/null

# ------------------------------------------------------------------ install files
D="${XDG_DATA_HOME:-$HOME/.local/share}"
for sub in color-schemes aurorae/themes plasma/desktoptheme plasma/look-and-feel plasma/plasmoids icons sounds wallpapers fonts; do
  [ -d "build/$sub" ] || continue
  mkdir -p "$D/$sub"
  for item in build/$sub/*; do
    rm -rf "$D/$sub/$(basename "$item")"
    cp -r "$item" "$D/$sub/"
  done
done
# Plasma looks for cursor themes in ~/.icons
if [ -d build/icons/xp-luna-cursors ]; then mkdir -p ~/.icons; rm -rf ~/.icons/xp-luna-cursors; cp -r build/icons/xp-luna-cursors ~/.icons/; fi
fc-cache -f "$D/fonts" >/dev/null 2>&1 || true
mkdir -p ~/.config/Kvantum
for k in build/Kvantum/*; do rm -rf ~/.config/Kvantum/"$(basename "$k")"; cp -r "$k" ~/.config/Kvantum/; done
# KWin script: borderless-windowed games go above the taskbar
mkdir -p "$D/kwin/scripts"
for k in kwin/*/; do n=$(basename "$k"); rm -rf "$D/kwin/scripts/$n"; cp -r "$k" "$D/kwin/scripts/$n"; done
kwriteconfig6 --file kwinrc --group Plugins --key xpborderlessfullscreenEnabled true
kwriteconfig6 --file kwinrc --group Plugins --key xpshortcutsEnabled true
"$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
"$QDBUS" org.kde.KWin /Scripting org.kde.kwin.Scripting.start >/dev/null 2>&1 || true
# Windows XP logon / logoff / shutdown sounds (Plasma 6 has no session sounds of its own)
if [ -d build/sounds/xp-luna ] && command -v systemctl >/dev/null; then
  mkdir -p "$D/xp-luna" "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
  install -m 755 session/xp-luna-sound "$D/xp-luna/xp-luna-sound"
  install -m 644 session/xp-luna-sounds.service "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/"
  systemctl --user daemon-reload
  systemctl --user enable xp-luna-sounds.service >/dev/null 2>&1 || true
fi
echo "Installed into $D"

# ------------------------------------------------------------------ login screen (optional, system-wide)
if [ "$SDDM" = 1 ]; then
  if [ -d build/sddm/xp-luna ]; then
    echo "Installing the login screen (sudo) ..."
    sudo rm -rf /usr/share/sddm/themes/xp-luna
    sudo cp -r build/sddm/xp-luna /usr/share/sddm/themes/
    if [ -d build/icons/xp-luna-cursors ]; then sudo rm -rf /usr/share/icons/xp-luna-cursors; sudo cp -r build/icons/xp-luna-cursors /usr/share/icons/; fi
    sudo mkdir -p /etc/sddm.conf.d
    printf '[Theme]\nCurrent=xp-luna\nCursorTheme=xp-luna-cursors\nCursorSize=32\n' | sudo tee /etc/sddm.conf.d/99-xp-luna.conf >/dev/null
    echo "Login screen installed (remove /etc/sddm.conf.d/99-xp-luna.conf to go back)"
  else
    echo "Login screen needs the XP artwork: run with --iso first" >&2
  fi
fi

[ "$APPLY" = 1 ] || exit 0

# ------------------------------------------------------------------ apply to the desktop
case "$VAR" in
  blue)   SCHEME=XPLunaBlue ;;
  olive)  SCHEME=XPLunaOlive ;;
  silver) SCHEME=XPLunaSilver ;;
esac
ID="xp-luna-$VAR"

backup="$HERE/backup/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup"
cp ~/.config/{kdeglobals,kwinrc,plasmarc,plasmashellrc,plasma-org.kde.plasma.desktop-appletsrc,kcminputrc,kscreenlockerrc,ksplashrc} "$backup/" 2>/dev/null || true
cp ~/.config/Kvantum/kvantum.kvconfig "$backup/" 2>/dev/null || true
echo "Your previous settings are backed up in $backup"

if [ "$LAYOUT" = 1 ]; then
  echo "Replacing your panels with the XP taskbar ..."
  plasma-apply-lookandfeel -a "org.local.$ID.desktop" --resetLayout >/dev/null
fi

plasma-apply-colorscheme "$SCHEME" >/dev/null
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "__aurorae__svg__$ID"
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft M
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight IAX
plasma-apply-desktoptheme "$ID" >/dev/null
kwriteconfig6 --file ~/.config/Kvantum/kvantum.kvconfig --group General --key theme "$SCHEME"
kwriteconfig6 --notify --file kdeglobals --group KDE --key widgetStyle kvantum
kwriteconfig6 --notify --file kdeglobals --group KDE --key LookAndFeelPackage "org.local.$ID.desktop"
kwriteconfig6 --file ksplashrc --group KSplash --key Theme "org.local.$ID.desktop"
kwriteconfig6 --file ksplashrc --group KSplash --key Engine KSplashQML

if [ -d build/fonts/xp-luna ]; then
  kwriteconfig6 --notify --file kdeglobals --group General --key font "Tahoma,9,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kwriteconfig6 --notify --file kdeglobals --group General --key menuFont "Tahoma,9,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kwriteconfig6 --notify --file kdeglobals --group General --key toolBarFont "Tahoma,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kwriteconfig6 --notify --file kdeglobals --group General --key smallestReadableFont "Tahoma,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kwriteconfig6 --notify --file kdeglobals --group WM --key activeFont "Trebuchet MS,10,-1,5,700,0,0,0,0,0,0,0,0,0,0,1"
fi
[ -d build/icons/xp-luna ] && kwriteconfig6 --notify --file kdeglobals --group Icons --key Theme xp-luna
[ -d build/icons/xp-luna-cursors ] && plasma-apply-cursortheme xp-luna-cursors >/dev/null
[ -d build/sounds/xp-luna ] && kwriteconfig6 --notify --file kdeglobals --group Sounds --key Theme xp-luna
[ -d build/wallpapers/XPBliss ] && plasma-apply-wallpaperimage "$D/wallpapers/XPBliss/contents/images/800x600.jpg" >/dev/null
if [ -d build/wallpapers/XPWelcome ]; then
  kwriteconfig6 --notify --file kscreenlockerrc --group Greeter --key WallpaperPlugin org.kde.image
  kwriteconfig6 --notify --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General \
    --key Image "file://$D/wallpapers/XPWelcome/contents/images/1920x1080.png"
fi

# Start menu widget: colour variant, and reload Plasma so updated widget code is used
if grep -q 'plugin=org.local.xpstartmenu' ~/.config/plasma-org.kde.plasma.desktop-appletsrc 2>/dev/null; then
  "$QDBUS" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "
    panels().forEach(function (p) { p.widgets('org.local.xpstartmenu').forEach(function (w) {
      w.currentConfigGroup = ['General']; w.writeConfig('variant', '$VAR'); }); });" >/dev/null 2>&1 || true
  systemctl --user restart plasma-plasmashell 2>/dev/null || true
fi
# Windows XP keyboard shortcuts (Win+E, Win+R, Win+Pause, Ctrl+Shift+Esc, ...)
command -v gdbus >/dev/null && python3 shortcuts/xp_shortcuts.py || echo "note: gdbus not found, XP shortcuts not set"
"$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
echo "Done: XP Luna ($VAR) applied. Log out and back in once so the title-bar font and splash take effect."
