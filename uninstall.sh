#!/usr/bin/env bash
# Remove XP Luna and switch back to Breeze (panels are left as they are).
# Your settings from before each --apply are in ./backup/<date>/ if you want them back exactly.
set -uo pipefail
cd "$(dirname "$0")"
D="${XDG_DATA_HOME:-$HOME/.local/share}"
QDBUS="$(command -v qdbus6 || command -v qdbus-qt6 || command -v qdbus || true)"

# back to Breeze first, so nothing points at files that are about to disappear
plasma-apply-colorscheme BreezeLight >/dev/null 2>&1 || true
plasma-apply-desktoptheme default >/dev/null 2>&1 || true
plasma-apply-cursortheme breeze_cursors >/dev/null 2>&1 || true
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme Breeze
kwriteconfig6 --notify --file kdeglobals --group KDE --key widgetStyle Breeze
kwriteconfig6 --notify --file kdeglobals --group KDE --key LookAndFeelPackage org.kde.breeze.desktop
kwriteconfig6 --notify --file kdeglobals --group Icons --key Theme breeze
kwriteconfig6 --notify --file kdeglobals --group Sounds --key Theme ocean
kwriteconfig6 --notify --file kdeglobals --group General --key font --delete
kwriteconfig6 --notify --file kdeglobals --group General --key menuFont --delete
kwriteconfig6 --notify --file kdeglobals --group General --key toolBarFont --delete
kwriteconfig6 --notify --file kdeglobals --group General --key smallestReadableFont --delete
kwriteconfig6 --notify --file kdeglobals --group WM --key activeFont --delete
kwriteconfig6 --file ksplashrc --group KSplash --key Theme org.kde.breeze.desktop
kwriteconfig6 --file kwinrc --group Plugins --key xpborderlessfullscreenEnabled false
kwriteconfig6 --file kwinrc --group Plugins --key xpshortcutsEnabled false
command -v gdbus >/dev/null && python3 shortcuts/xp_shortcuts.py --remove
kwriteconfig6 --notify --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image --delete

rm -rf "$D"/color-schemes/XPLuna*.colors "$D"/aurorae/themes/xp-luna-* "$D"/plasma/desktoptheme/xp-luna-* \
       "$D"/plasma/look-and-feel/org.local.xp-luna-*.desktop "$D"/plasma/plasmoids/org.local.xpstartmenu \
       "$D"/icons/xp-luna "$D"/icons/xp-luna-cursors ~/.icons/xp-luna-cursors "$D"/sounds/xp-luna \
       "$D"/wallpapers/XPBliss "$D"/wallpapers/XPWelcome "$D"/fonts/xp-luna "$D"/kwin/scripts/xpborderlessfullscreen "$D"/kwin/scripts/xpshortcuts \
       ~/.config/Kvantum/XPLuna*
systemctl --user disable xp-luna-sounds.service >/dev/null 2>&1 || true
rm -f "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/xp-luna-sounds.service"
rm -rf "$D/xp-luna"
systemctl --user daemon-reload 2>/dev/null || true
fc-cache -f >/dev/null 2>&1 || true
"$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true

if [ -e /etc/sddm.conf.d/99-xp-luna.conf ] || [ -d /usr/share/sddm/themes/xp-luna ]; then
  echo "Removing the XP login screen (sudo) ..."
  sudo rm -rf /etc/sddm.conf.d/99-xp-luna.conf /usr/share/sddm/themes/xp-luna /usr/share/icons/xp-luna-cursors
fi

if grep -q 'plugin=org.local.xpstartmenu' ~/.config/plasma-org.kde.plasma.desktop-appletsrc 2>/dev/null; then
  echo "Your panel still holds the XP Start menu widget; restore your old panels from a backup:"
  echo "  copy backup/<date>/plasma-org.kde.plasma.desktop-appletsrc and plasmashellrc into ~/.config/"
  echo "  then run: systemctl --user restart plasma-plasmashell"
fi
echo "XP Luna removed. Log out and back in to finish."
