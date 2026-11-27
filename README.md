# XP Luna for KDE Plasma 6

A Windows XP "Luna" look for KDE Plasma 6, built from **your own Windows XP install disc**.
Point the installer at your XP `.iso` and it extracts the original artwork, builds the themes and applies them.

This repository contains **no Microsoft files**: only the code that turns your disc's files into Plasma themes.
Everything taken from the disc stays on your computer.

## What you get

- **Window borders:** the real Luna title bar, frame and minimize / maximize / close buttons (Aurorae).
- **Taskbar:** XP's taskbar, task buttons and the light-blue notification area.
- **Start button and Start menu:** a two-column XP Start menu with pinned and most-used programs, My Documents / My Computer / Control Panel, All Programs, search, Log Off and XP's **Turn off computer** dialog (Stand By, Turn Off, Restart).
- **Widgets in every Qt/KDE app:** XP push buttons, checkboxes, radio buttons, scrollbars, tabs, progress bars and sliders (Kvantum).
- **Icons, cursors and sounds:** XP's icons mapped onto KDE names, XP's cursors and XP's sound scheme.
- **Session sounds:** XP's startup sound when you log in after booting (the logon sound for later logins), and its shutdown sound when you shut down or restart (the logoff sound when you only log off). A small systemd user service plays them, because Plasma 6 has no session sounds of its own.
- **Fonts and wallpaper:** Tahoma, Trebuchet MS and Franklin Gothic, plus Bliss.
- **Startup screens:** the XP "welcome" splash after login, a Welcome-style lock-screen background and, optionally, the XP Welcome login screen.
- **Colour schemes:** Blue, Olive Green and Silver, the three Luna colour schemes.
- **Language:** English and Brazilian Portuguese with XP's own wording ("start"/"iniciar", "welcome"/"bem-vindo"), following the system language.
- **Games:** borderless-windowed games go above the taskbar (a small KWin script makes them real fullscreen).

## Requirements

- KDE Plasma 6 (tested on Plasma 6.6, Wayland, Kubuntu 26.04).
- A Windows XP installation disc image (`.iso`) that you are licensed to use. Tested with Windows XP Professional x64; 32-bit (`I386`) discs are supported but less tested.
- These packages:

| Distro | Command |
|---|---|
| Kubuntu / Ubuntu / Debian | `sudo apt install python3-pil python3-pyqt6.qtquick qt6-style-kvantum 7zip cabextract icoutils librsvg2-bin x11-apps fontconfig` |
| Fedora | `sudo dnf install python3-pillow python3-pyqt6 kvantum p7zip p7zip-plugins cabextract icoutils librsvg2-tools xcursorgen fontconfig` |
| Arch / Manjaro | `sudo pacman -S python-pillow python-pyqt6 kvantum 7zip cabextract icoutils librsvg xorg-xcursorgen fontconfig` |

Package names on other distros vary. The installer lists anything missing before it changes anything.
On older Ubuntu releases, `7zip` is called `p7zip-full`.

## Install

```sh
git clone https://github.com/MegaManx3163/xp-luna-plasma.git xp-luna
cd xp-luna
./install.sh --iso ~/Downloads/windows-xp.iso --apply
```

That extracts the artwork from the disc into `./iso-extract`, builds everything, installs it for your user and switches your desktop to XP Luna Blue.
Your panels are left alone. Log out and back in once, so the title-bar font and the splash screen take effect.

To also get the **XP taskbar** (Start button, task buttons, tray, clock), add `--layout`.
This replaces your current panels; your old panel setup is saved in `./backup/<date>/`.

```sh
./install.sh --apply --layout
```

To also get the **XP Welcome login screen** (system-wide, asks for your password), run:

```sh
./install.sh --login-screen
```

The ISO is only needed the first time. Later runs reuse `./iso-extract`.

## Colour schemes

```sh
./install.sh --apply olive      # Olive Green
./install.sh --apply silver     # Silver
./install.sh --apply blue       # Blue (default)
```

Switch with `install.sh`, not just the Global Theme page in System Settings: the widget style (Kvantum) and the Start menu colours aren't part of a Plasma global theme.

## Language

Everything with text follows the system language, in English or Brazilian Portuguese (Português do Brasil), using Windows XP's own wording:

| | English | Português (Brasil) |
|---|---|---|
| Start button | start | iniciar |
| Start menu, Turn off dialog | All Programs, My Documents, Turn Off… | Todos os programas, Meus documentos, Desativar… |
| Splash after login | welcome | bem-vindo |
| Login screen | To begin, click your user name | Para começar, clique no seu nome de usuário |

The desktop parts follow Plasma's language (System Settings → Language & Time → Region & Language → Language).
The login screen follows the system locale (`LANG`) that SDDM runs with.
Any other language falls back to English.
To force the Start menu to one language, set the widget's `language` option to `en` or `pt_BR`.

## Keyboard shortcuts

`--apply` sets Windows XP's shortcuts. They can all be changed in System Settings → Keyboard → Shortcuts.

| Keys | Windows XP | Opens on Plasma |
|---|---|---|
| Win, Ctrl+Esc | Start menu | XP Start menu |
| Win+Pause/Break | System Properties | Info Center |
| Win+E | My Computer / Explorer | Dolphin |
| Win+R | Run | KRunner |
| Win+F | Search | KRunner |
| Win+M, Win+Shift+M | Minimize all, undo | Minimize all windows, restore them |
| Win+D | Show desktop | Show desktop (Plasma default) |
| Win+L | Lock computer | Lock screen (Plasma default) |
| Win+U | Utility Manager | Accessibility settings |
| Win+F1 | Help and Support | Help Center |
| Ctrl+Shift+Esc | Task Manager | System Monitor |

Keys XP needs are taken from whatever had them: Win+R from Konsole (which keeps Ctrl+Alt+T) and Win+F1 from "switch to desktop 1" (which keeps Ctrl+F1).
`./uninstall.sh` removes the XP shortcuts again.

## Uninstall

```sh
./uninstall.sh
```

This removes everything the installer added and switches back to Breeze.
If you used `--layout`, restore your old panels from `./backup/<date>/` (the script tells you how).

## Notes and troubleshooting

- **Notification area width:** the light-blue tray area is part of the taskbar image and assumes your screen width (detected automatically) and about 420 px of tray icons.
  To change it, run `XP_TRAY_WIDTH=500 ./install.sh`, or use `XP_TRAY_WIDTH=0` for none.
  Set `XP_SCREEN_WIDTH` if the detection is wrong.
- **A game still sits under the taskbar:** add its window class to `GAMES` at the top of `kwin/xpborderlessfullscreen/contents/code/main.js` and run `./install.sh` again.
- **Lock screen:** Plasma 6 doesn't let themes replace the lock screen itself, so it keeps Plasma's unlock controls on an XP Welcome background.
- **Without an XP disc:** `./install.sh --apply` still builds a drawn approximation of the window borders, taskbar and widgets, with no XP icons, sounds, fonts or Start menu.

## How it works

- `extract_iso.py` finds the needed files on the disc, decompresses them, and pulls bitmaps, icons and cursors out of `luna.msstyles`, `shell32.dll`, `explorer.exe`, `logonui.exe`, `msgina.dll` and friends.
- `build.py` turns them into Plasma themes, using the sizes and colours from Luna's own theme files, for all three colour schemes.
- `kvantum.py` builds the Kvantum widget theme.
- `templates/` holds the QML for the Start menu, splash and login screen.
- `kwin/` holds the KWin script for borderless games.
- `shortcuts/xp_shortcuts.py` sets the XP keyboard shortcuts; `kwin/xpshortcuts` adds Win+M.
- `session/` holds the systemd user service that plays the XP logon / logoff / shutdown sounds.

## Legal

This project is not affiliated with or endorsed by Microsoft.
Windows, Windows XP and the Windows logo are trademarks of Microsoft Corporation.
The artwork, icons, sounds and fonts used by the installed theme come from your own Windows XP disc and remain Microsoft's property.
They are used on your computer only. Don't redistribute the contents of `iso-extract/` or `build/`.

The code in this repository is licensed under the GNU General Public License v3.0 or later (see `LICENSE`).

## Credits

The code in this repository was written by Claude, an AI model made by Anthropic, working with the project's owner, who directed and tested it.
