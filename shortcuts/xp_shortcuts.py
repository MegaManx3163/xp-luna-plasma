#!/usr/bin/env python3
"""Set Windows XP keyboard shortcuts in Plasma 6 through kglobalaccel (which also saves them).

    python3 shortcuts/xp_shortcuts.py          apply
    python3 shortcuts/xp_shortcuts.py --remove  give the keys back (XP actions get no shortcut)

Win+M / Win+Shift+M (minimize all / restore) come from the xpshortcuts KWin script.
"""
import subprocess
import sys

META, SHIFT, CTRL, ALT = 0x10000000, 0x02000000, 0x04000000, 0x08000000
KEY = {"Pause": 0x01000008, "E": 0x45, "R": 0x52, "F": 0x46, "U": 0x55, "F1": 0x01000030,
       "F2": 0x01000031, "Esc": 0x01000000, "T": 0x54, "Meta": 0x01000022}

# (component, action, component name, action name) -> keys; first key is what XP used
XP = [
    (("org.kde.kinfocenter.desktop", "_launch", "Info Center", "Launch Info Center"), [META | KEY["Pause"]]),
    (("org.kde.dolphin.desktop", "_launch", "Dolphin", "Launch Dolphin"), [META | KEY["E"]]),
    (("org.kde.krunner.desktop", "_launch", "KRunner", "Launch KRunner"),
     [META | KEY["R"], META | KEY["F"], ALT | KEY["F2"]]),
    (("kcm_access.desktop", "_launch", "Accessibility", "Launch Accessibility"), [META | KEY["U"]]),
    (("org.kde.khelpcenter.desktop", "_launch", "Help Center", "Launch Help Center"), [META | KEY["F1"]]),
    (("org.kde.plasma-systemmonitor.desktop", "_launch", "System Monitor", "Launch System Monitor"),
     [CTRL | SHIFT | KEY["Esc"]]),
    (("plasmashell", "activate application launcher", "plasmashell", "Activate Application Launcher"),
     [KEY["Meta"], ALT | KEY["F1"], CTRL | KEY["Esc"]]),     # the Windows key alone
]
# keys XP needs that KDE (or you) had given to something else: remove them there
FREE = [
    (("org.kde.konsole.desktop", "_launch", "Konsole", "Launch Konsole"), META | KEY["R"]),
    (("kwin", "Switch to Desktop 1", "KWin", "Switch to Desktop 1"), META | KEY["F1"]),
]


def gv_list(strings):
    return "[" + ",".join("'" + s.replace("'", "\\'") + "'" for s in strings) + "]"


def call(method, *args):
    r = subprocess.run(["gdbus", "call", "--session", "--dest", "org.kde.kglobalaccel",
                        "--object-path", "/kglobalaccel", "--method", f"org.kde.KGlobalAccel.{method}", *args],
                       capture_output=True, text=True)
    if r.returncode:
        print(f"warning: {method} failed: {r.stderr.strip()}", file=sys.stderr)
    return r.stdout


def current(action):
    out = call("shortcutKeys", gv_list(action))     # e.g. ([([268435538],), ([67108948],)],)
    import re
    return [int(m.group(1)) for m in re.finditer(r"\(\[(\d+)", out)]


def set_keys(action, keys):
    call("doRegister", gv_list(action))
    # kglobalaccel reads every QKeySequence as exactly 4 ints: anything else makes KWin abort
    seqs = "[" + ",".join(f"([{k}, 0, 0, 0],)" for k in keys) + "]" if keys else "@a(ai) []"
    call("setShortcutKeys", gv_list(action), seqs, "uint32 4")   # 4 = NoAutoloading: use exactly these


def main():
    remove = "--remove" in sys.argv
    if not remove:
        for action, key in FREE:
            keys = current(action)
            if key in keys:
                set_keys(action, [k for k in keys if k != key])
    for action, keys in XP:
        if remove:
            keep = [k for k in current(action) if k not in keys]
            set_keys(action, keep)
        else:
            set_keys(action, list(dict.fromkeys(keys + current(action))))
    print("Windows XP shortcuts " + ("removed" if remove else "set"))


if __name__ == "__main__":
    main()
