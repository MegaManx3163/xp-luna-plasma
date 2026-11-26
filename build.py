#!/usr/bin/env python3
"""Generate the XP Luna themes (Blue, Olive Green, Silver) for KDE Plasma 6.

The code here contains no Microsoft files. When ./iso-extract exists (made by
extract_iso.py from the user's own Windows XP disc) the real Luna bitmaps, icons,
cursors, sounds and fonts are used; otherwise drawn approximations are built.

Output goes to ./build/ in the same layout as ~/.local/share. Normally run via install.sh.
"""
from pathlib import Path
import colorsys, os, shutil, sys, textwrap
import kvantum, raster, luna_assets

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "build"
NAME = "XP Luna Blue"
ID = "xp-luna-blue"

# ----------------------------------------------------------------- helpers
def w(path, text):
    p = OUT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(textwrap.dedent(text).lstrip())
    return p

def svg(width, height, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n'
            f'<defs>{defs}</defs>\n{body}\n</svg>\n')

def lingrad(gid, stops, vertical=True, x1=0, y1=0, x2=None, y2=None, units="objectBoundingBox"):
    if x2 is None:
        x2, y2 = (0, 1) if vertical else (1, 0)
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return (f'<linearGradient id="{gid}" gradientUnits="{units}" '
            f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>')

def radgrad(gid, stops, cx=.9, cy=.9, r=1.27):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return (f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" fx="{cx}" fy="{cy}" r="{r}">{s}'
            f'</radialGradient>')

def shade(hexcol, factor):
    """factor >1 lightens, <1 darkens (HLS lightness)."""
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    l = max(0, min(1, l * factor))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return "#%02x%02x%02x" % tuple(round(v * 255) for v in (r, g, b))

def rgb(hexcol):
    return ",".join(str(int(hexcol[i:i + 2], 16)) for i in (1, 3, 5))

# ----------------------------------------------------------------- palette
P = dict(
    window="#ECE9D8", view="#FFFFFF", text="#000000", button="#F4F3EE",
    select="#316AC5", tooltip="#FFFFE1", link="#0000FF", visited="#800080",
    title="#0054E3", title_inactive="#7A96DF", hover="#F8B330", disabled="#ACA899",
    negative="#C00000", positive="#2E8B23", neutral="#C27C0E",
    panel="#245EDB",
)

BASE_P = dict(P)
VARIANTS = {   # id suffix -> (luna.msstyles colour name, display name, colour-scheme / Kvantum name)
    "blue": ("BLUE", "XP Luna Blue", "XPLunaBlue"),
    "olive": ("HOMESTEAD", "XP Luna Olive Green", "XPLunaOlive"),
    "silver": ("METALLIC", "XP Luna Silver", "XPLunaSilver"),
}
V, SCHEME = "blue", "XPLunaBlue"


def set_variant(v):
    """Switch every module-level setting to one of the Luna colour variants."""
    global V, ID, NAME, SCHEME, P
    key, NAME, SCHEME = VARIANTS[v]
    V, ID = v, f"xp-luna-{v}"
    luna_assets.VARIANT = key
    P = dict(BASE_P, panel_text="#FFFFFF", caption_text="#FFFFFF", inactive_caption_text="#D8E4F8",
             caption_shadow="#0A1883", menubar=BASE_P["window"])
    if luna_assets.available():
        c = lambda sec, k, d: luna_assets.ini_color(sec, k, default=d)
        P.update(
            window=c("SysMetrics", "Btnface", P["window"]), menubar=c("SysMetrics", "MenuBar", P["window"]),
            select=c("SysMetrics", "Highlight", P["select"]), title=c("SysMetrics", "ActiveCaption", P["title"]),
            title_inactive=c("SysMetrics", "InactiveCaption", P["title_inactive"]),
            disabled=c("SysMetrics", "GrayText", P["disabled"]),
            caption_text=c("SysMetrics", "CaptionText", "#FFFFFF"),
            inactive_caption_text=c("SysMetrics", "InactiveCaptionText", "#D8E4F8"),
            caption_shadow=c("Window", "TextShadowColor", "#0A1883"),
            panel=c("TaskBar.BackgroundBottom", "FillColorHint", P["panel"]),
            panel_text=c("TaskBand::Toolbar", "TextColor", "#FFFFFF"),
        )

# Luna title bar, top -> bottom (active / inactive)
TITLE = [(0, "#0B4FD6"), (.034, "#3D95FF"), (.10, "#0A66F5"), (.20, "#0058EE"),
         (.45, "#0055EB"), (.80, "#0062F7"), (.90, "#0066FF"), (.95, "#005BFF"),
         (.966, "#003DD7"), (1, "#003DD7")]
TITLE_IN = [(0, "#7591DC"), (.034, "#A9BFEF"), (.06, "#94AFE8"), (.08, "#97B4E9"),
            (.14, "#82A5E4"), (.17, "#7C9FE2"), (.25, "#7996DE"), (.56, "#7B99E1"),
            (.81, "#82A9E9"), (.89, "#80A5E7"), (.94, "#7B96E1"), (.97, "#7A93DF"),
            (1, "#8DA3E0")]
# window side frame, outer -> inner
FRAME = ["#0026B0", "#166AEE", "#0855DD", "#0841D0"]
FRAME_IN = ["#6E8BD8", "#A3B7EA", "#9AB0E8", "#7A96DF"]

# ================================================================ colors
def color_scheme():
    sets = {
        "Window": (P["window"], P["text"]),
        "View": (P["view"], P["text"]),
        "Button": (P["button"], P["text"]),
        "Selection": (P["select"], "#FFFFFF"),
        "Tooltip": (P["tooltip"], P["text"]),
        "Complementary": (P["panel"], P["panel_text"]),
        "Header": (P["title"], P["caption_text"]),
    }
    out = [f"[General]\nName={NAME}\nColorScheme={SCHEME}\nshadeSortColumn=false\n"
           "contrast=4\n\n[KDE]\ncontrast=4\n"]
    for nm, (bg, fg) in sets.items():
        light_fg = nm in ("Selection", "Complementary", "Header")
        inactive = "#BFCDF0" if light_fg else "#6D6D6D"
        out.append(f"""
[Colors:{nm}]
BackgroundNormal={rgb(bg)}
BackgroundAlternate={rgb(shade(bg, .97) if bg != '#FFFFFF' else '#F7F7F2')}
ForegroundNormal={rgb(fg)}
ForegroundInactive={rgb(inactive)}
ForegroundActive={rgb('#FFFFFF' if light_fg else P['select'])}
ForegroundLink={rgb('#FFFFFF' if light_fg else P['link'])}
ForegroundVisited={rgb('#E0D0FF' if light_fg else P['visited'])}
ForegroundNegative={rgb('#FFB0B0' if light_fg else P['negative'])}
ForegroundNeutral={rgb('#FFE08A' if light_fg else P['neutral'])}
ForegroundPositive={rgb('#B5F5A8' if light_fg else P['positive'])}
DecorationFocus={rgb(P['select'])}
DecorationHover={rgb(P['hover'])}
""")
    out.append(f"""
[Colors:Window][Inactive]
ForegroundNormal={rgb('#444444')}

[WM]
activeBackground={rgb(P['title'])}
activeBlend={rgb('#3D95FF')}
activeForeground={rgb(P['caption_text'])}
inactiveBackground={rgb(P['title_inactive'])}
inactiveBlend={rgb('#9DB9EB')}
inactiveForeground={rgb(P['inactive_caption_text'])}
""")
    w(f"color-schemes/{SCHEME}.colors", "".join(out))

# ================================================================ aurorae
B, TH = 4, 29            # side border, full title-bar height (incl. top edge)
BTN = 21

def aurorae():
    base = f"aurorae/themes/{ID}"
    defs, body = [], []
    for st, title, frame in (("", TITLE, FRAME), ("-inactive", TITLE_IN, FRAME_IN)):
        g = f"t{st}"
        defs.append(lingrad(g, title))
        pre = f"decoration{st}"
        ox = 0 if not st else 100           # keep elements apart on the canvas
        # top-left corner: rounded r=4, darker outer line on the left
        body.append(f'<g id="{pre}-topleft"><path d="M{ox+4},0 A4,4 0 0 0 {ox},4 V{TH} H{ox+4} Z" '
                    f'fill="url(#{g})"/><rect x="{ox}" y="4" width="1" height="{TH-4}" '
                    f'fill="{frame[0]}" opacity=".55"/></g>')
        body.append(f'<g id="{pre}-top"><rect x="{ox+10}" y="0" width="10" height="{TH}" fill="url(#{g})"/></g>')
        body.append(f'<g id="{pre}-topright"><path d="M{ox+30},0 A4,4 0 0 1 {ox+34},4 V{TH} H{ox+30} Z" '
                    f'fill="url(#{g})"/><rect x="{ox+33}" y="4" width="1" height="{TH-4}" '
                    f'fill="{frame[0]}" opacity=".55"/></g>')
        y0 = 40
        body.append(f'<g id="{pre}-left">' + "".join(
            f'<rect x="{ox+i}" y="{y0}" width="1" height="10" fill="{c}"/>' for i, c in enumerate(frame)) + '</g>')
        body.append(f'<g id="{pre}-right">' + "".join(
            f'<rect x="{ox+33-i}" y="{y0}" width="1" height="10" fill="{c}"/>' for i, c in enumerate(frame)) + '</g>')
        body.append(f'<g id="{pre}-center"><rect x="{ox+10}" y="{y0}" width="10" height="10" fill="{P["window"]}"/></g>')
        y1 = 60
        body.append(f'<g id="{pre}-bottom">' + "".join(
            f'<rect x="{ox+10}" y="{y1+3-i}" width="10" height="1" fill="{c}"/>' for i, c in enumerate(frame)) + '</g>')
        for side, bx in (("bottomleft", 0), ("bottomright", 30)):
            cells = []
            for i in range(4):
                for j in range(4):
                    # distance from the outer edge, both axes -> pick the outer-most colour
                    dx = i if side == "bottomleft" else 3 - i
                    cells.append(f'<rect x="{ox+bx+i}" y="{y1+j}" width="1" height="1" '
                                 f'fill="{frame[min(dx, 3 - j)]}"/>')
            body.append(f'<g id="{pre}-{side}">{"".join(cells)}</g>')
        # maximised: title bar only, square corners
        mpre = "decoration-maximized" + st
        body.append(f'<g id="{mpre}-center"><rect x="{ox+50}" y="0" width="10" height="{TH}" fill="url(#{g})"/></g>')

    w(f"{base}/decoration.svg", svg(140, 70, "\n".join(body), "".join(defs)))

    # ---- buttons
    blue = ["#0054E9", "#2263D5", "#4479E4", "#A3BBEC", "#FFFFFF"]
    red = ["#CC4600", "#DC6527", "#CD7546", "#FFCCB2", "#FFFFFF"]
    offs = [0, .55, .70, .90, 1]

    glyphs = {
        "close": '<path d="M6.5,6.5 L14.5,14.5 M14.5,6.5 L6.5,14.5" stroke="#fff" stroke-width="2.2" '
                 'stroke-linecap="square" fill="none"/>',
        "minimize": '<rect x="6" y="13" width="7" height="3" fill="#fff"/>',
        "maximize": '<rect x="5.5" y="5.5" width="10" height="10" fill="none" stroke="#fff"/>'
                    '<rect x="5" y="5" width="11" height="3" fill="#fff"/>',
        "restore": '<rect x="8" y="4" width="9" height="3" fill="#fff"/>'
                   '<path d="M16.5,4 V12.5 H13 M8.5,4 V8" stroke="#fff" fill="none"/>'
                   '<rect x="4.5" y="8.5" width="8" height="8" fill="none" stroke="#fff"/>'
                   '<rect x="4" y="8" width="9" height="3" fill="#fff"/>',
    }
    states = {  # state -> (lightness factor, opacity, glyph opacity)
        "active": (1.0, 1, 1), "hover": (1.18, 1, 1), "pressed": (.82, 1, 1),
        "deactivated": (1.0, .45, .6),
        "inactive": (1.0, .55, .9), "hover-inactive": (1.18, .85, 1),
        "pressed-inactive": (.82, .85, 1), "deactivated-inactive": (1.0, .35, .6),
    }
    for name, glyph in glyphs.items():
        base_cols = red if name == "close" else blue
        d, b = [], []
        for i, (st, (f, op, gop)) in enumerate(states.items()):
            gid = f"g{i}"
            d.append(radgrad(gid, [(o, shade(c, f) if c != "#FFFFFF" else c) for o, c in zip(offs, base_cols)]))
            x = i * 25
            b.append(f'<g id="{st}-center" opacity="{op}"><g transform="translate({x},0)">'
                     f'<rect x=".5" y=".5" width="{BTN-1}" height="{BTN-1}" rx="3" ry="3" '
                     f'fill="url(#{gid})" stroke="#FFFFFF" stroke-width="1"/>'
                     f'<g opacity="{gop}">{glyph}</g></g></g>')
        w(f"{base}/{name}.svg", svg(25 * len(states), BTN, "\n".join(b), "".join(d)))

    if luna_assets.available():
        luna_assets.aurorae(OUT / base)

    w(f"{base}/{ID}rc", f"""
        [General]
        ActiveTextColor={rgb(P['caption_text'])},255
        InactiveTextColor={rgb(P['inactive_caption_text'])},255
        UseTextShadow=true
        ActiveTextShadowColor={rgb(P['caption_shadow'])},255
        InactiveTextShadowColor=0,0,0,0
        TextShadowOffsetX=1
        TextShadowOffsetY=1
        TitleAlignment=Left
        TitleVerticalAlignment=Center
        Animation=0
        Shadow=true

        [Layout]
        BorderLeft={B}
        BorderRight={B}
        BorderBottom={B}
        TitleEdgeTop=5
        TitleEdgeBottom=3
        TitleEdgeLeft=5
        TitleEdgeRight=4
        TitleBorderLeft=4
        TitleBorderRight=4
        TitleHeight={TH-8}
        ButtonWidth={BTN}
        ButtonHeight={BTN}
        ButtonSpacing=2
        ButtonMarginTop=0
        ExplicitButtonSpacer=4
        TitleEdgeTopMaximized=2
        TitleEdgeBottomMaximized=2
        TitleEdgeLeftMaximized=2
        TitleEdgeRightMaximized=2
        PaddingTop=0
        PaddingBottom=0
        PaddingLeft=0
        PaddingRight=0
        """)
    w(f"{base}/metadata.desktop", f"""
        [Desktop Entry]
        Name={NAME}
        Comment=Windows XP Luna style window decoration
        X-KDE-PluginInfo-Author=local
        X-KDE-PluginInfo-Name={ID}
        X-KDE-PluginInfo-Version=0.1
        X-KDE-PluginInfo-License=GPL_V3
        X-KDE-PluginInfo-EnabledByDefault=true
        """)

# ================================================================ plasma style
PANEL_H = 30
TRAY_W = int(os.environ.get("XP_TRAY_WIDTH", 420))  # light-blue tray area at the right of the taskbar (0 = none)


def screen_width():
    """Width of the primary screen: the tray area is baked into a full-width taskbar image."""
    if os.environ.get("XP_SCREEN_WIDTH"):
        return int(os.environ["XP_SCREEN_WIDTH"])
    try:
        import json, subprocess
        outs = json.loads(subprocess.run(["kscreen-doctor", "-j"], capture_output=True, timeout=10).stdout)["outputs"]
        outs = [o for o in outs if o.get("enabled")]
        o = sorted(outs, key=lambda o: o.get("priority", 99))[0]
        mode = next(m for m in o["modes"] if m["id"] == o["currentModeId"])
        w = mode["size"]["width"]
        return round(w / o.get("scale", 1)) if o.get("scale") else w
    except Exception:
        return 1920
TASKBAR = [(0, "#1F2F86"), (.03, "#3165C4"), (.06, "#3682E5"), (.10, "#4490E6"),
           (.12, "#3883E5"), (.15, "#2B71E0"), (.18, "#2663DA"), (.20, "#235BD6"),
           (.23, "#2258D5"), (.38, "#2157D6"), (.54, "#245DDB"), (.86, "#2562DF"),
           (.89, "#245FDC"), (.92, "#2158D4"), (.95, "#1D4EC0"), (.98, "#1941A5"), (1, "#1941A5")]

def frame9(prefix, x, y, wd, ht, c, fill, extra="", gdefs=""):
    """9-slice frame around (x,y,wd,ht) with corner size c; `fill` draws the full shape
    once per element using a clip, so gradients stay continuous."""
    parts = {
        "topleft": (x, y, c, c), "top": (x + c, y, wd - 2 * c, c), "topright": (x + wd - c, y, c, c),
        "left": (x, y + c, c, ht - 2 * c), "center": (x + c, y + c, wd - 2 * c, ht - 2 * c),
        "right": (x + wd - c, y + c, c, ht - 2 * c),
        "bottomleft": (x, y + ht - c, c, c), "bottom": (x + c, y + ht - c, wd - 2 * c, c),
        "bottomright": (x + wd - c, y + ht - c, c, c),
    }
    rects = [((f"{prefix}-{k}" if prefix else k), *r) for k, r in parts.items()]
    imgs = raster.slices(gdefs, [(fill, rects)], x + wd, y + ht)
    return "", imgs + extra


def hints(prefix, x, y, top, bottom, left, right):
    p = f"{prefix}-" if prefix else ""
    return (f'<rect id="{p}hint-top-margin" x="{x}" y="{y}" width="1" height="{top}" fill="none"/>'
            f'<rect id="{p}hint-bottom-margin" x="{x+2}" y="{y}" width="1" height="{bottom}" fill="none"/>'
            f'<rect id="{p}hint-left-margin" x="{x+4}" y="{y}" width="{left}" height="1" fill="none"/>'
            f'<rect id="{p}hint-right-margin" x="{x+4}" y="{y+2}" width="{right}" height="1" fill="none"/>')

def plasma_style():
    base = f"plasma/desktoptheme/{ID}"
    # --- taskbar: gradient in the centre, zero-size borders, no content margins
    g = lingrad("tb", TASKBAR)
    body = (f'<rect id="center" x="0" y="0" width="40" height="{PANEL_H}" fill="url(#tb)"/>'
            + hints("", 50, 0, 0, 0, 0, 0))
    # vertical panels: same gradient rotated
    g += lingrad("tbv", TASKBAR, vertical=False)
    w(f"{base}/widgets/panel-background.svg", svg(60, PANEL_H, body, g))

    # --- task buttons (3px transparent band above / 2px below so the
    #     panel itself can stay margin-free and the Start button full height)
    TB = dict(
        normal=([(0, "#5C9BFB"), (.12, "#3C81F3"), (.85, "#3779EC"), (1, "#2E68DA")], "#1B47B5", "#7FB0FF"),
        minimized=([(0, "#5C9BFB"), (.12, "#3C81F3"), (.85, "#3779EC"), (1, "#2E68DA")], "#1B47B5", "#7FB0FF"),
        hover=([(0, "#7DB4FF"), (.12, "#53A3FF"), (.85, "#4B93F8"), (1, "#3D7FEA")], "#1B47B5", "#A8CCFF"),
        focus=([(0, "#103A9C"), (.15, "#1E52B7"), (1, "#1F57C2")], "#0F2E8A", None),
        attention=([(0, "#FFC85A"), (.15, "#F4A700"), (1, "#D98A00")], "#9A5C00", "#FFE2A0"),
    )
    defs, body = [], []
    W, H, C = 40, PANEL_H, 6
    for i, (pre, (stops, border, hi)) in enumerate(TB.items()):
        x = i * (W + 10)
        defs.append(lingrad(f"tk{i}", stops))
        shape = (f'<rect x="{x+.5}" y="3.5" width="{W-1}" height="{H-6}" rx="3" fill="url(#tk{i})" stroke="{border}"/>')
        if hi:
            shape += f'<path d="M{x+3},4.5 H{x+W-3}" stroke="{hi}" stroke-width="1"/>'
        else:  # pressed: inner shadow on top/left
            shape += (f'<path d="M{x+1.5},{H-3} V5.5 Q{x+1.5},4.5 {x+3},4.5 H{x+W-2}" stroke="#0B2570" '
                      f'stroke-width="1" fill="none" opacity=".8"/>')
        d, b = frame9(pre, x, 0, W, H, C, shape, gdefs=defs[-1])
        defs.append(d)
        body.append(b + hints(pre, x, H + 2, 5, 4, 7, 6))
    w(f"{base}/widgets/tasks.svg", svg(5 * (W + 10), H + 12, "\n".join(body), "".join(defs)))

    if luna_assets.available():
        luna_assets.plasma_taskbar(OUT / base, PANEL_H, TRAY_W, SCREEN_W)

    # --- popups / tooltips / desktop widgets: Luna-blue rounded panel
    def popup(file, stops, border, radius, pad):
        W2 = H2 = 60
        g = lingrad("pg", stops)
        shape = (f'<rect x=".5" y=".5" width="{W2-1}" height="{H2-1}" rx="{radius}" fill="url(#pg)" '
                 f'stroke="{border}"/><rect x="1.5" y="1.5" width="{W2-3}" height="{H2-3}" rx="{radius-1}" '
                 f'fill="none" stroke="#FFFFFF" stroke-opacity=".28"/>')
        d, b = frame9("", 0, 0, W2, H2, radius + 2, shape, gdefs=g)
        b += hints("", 70, 0, pad, pad, pad, pad)
        w(f"{base}/{file}", svg(90, H2, b, g + d))

    pc = P["panel"]
    pop = [(0, shade(pc, 1.18)), (.06, shade(pc, 1.06)), (1, shade(pc, .88))]
    edge = shade(pc, .55)
    popup("dialogs/background.svg", pop, edge, 5, 6)
    popup("widgets/background.svg", pop, edge, 5, 8)
    popup("widgets/tooltip.svg", pop, edge, 4, 5)
    shutil.copy(OUT / base / "dialogs/background.svg", OUT / base / "opaque/dialogs/background.svg") \
        if (OUT / base / "opaque/dialogs").mkdir(parents=True, exist_ok=True) is None else None

    # colours for everything drawn on top of the theme (white on blue)
    sets = {"Window": pc, "View": shade(pc, .9), "Button": shade(pc, 1.12),
            "Selection": shade(pc, 1.3) if V == "blue" else P["select"], "Tooltip": pc,
            "Complementary": pc, "Header": shade(pc, .9)}
    fg = P["panel_text"]
    fg_in = shade(fg, .8) if fg.upper() == "#FFFFFF" else shade(fg, 1.8)
    out = []
    for nm, bg in sets.items():
        out.append(f"""
[Colors:{nm}]
BackgroundNormal={rgb(bg)}
BackgroundAlternate={rgb(shade(bg, .93))}
ForegroundNormal={rgb(fg)}
ForegroundInactive={rgb(fg_in)}
ForegroundActive=255,255,255
ForegroundLink=255,240,170
ForegroundVisited=230,210,255
ForegroundNegative=255,160,150
ForegroundNeutral=255,220,120
ForegroundPositive=170,240,150
DecorationFocus=255,255,255
DecorationHover={rgb(P['hover'])}
""")
    w(f"{base}/colors", "".join(out))
    w(f"{base}/plasmarc", """
        [ContrastEffect]
        enabled=false

        [AdaptiveTransparency]
        enabled=false
        """)
    w(f"{base}/metadata.json", f"""
        {{
            "KPlugin": {{
                "Authors": [{{ "Name": "local" }}],
                "Description": "{NAME} taskbar and popups",
                "Id": "{ID}",
                "Name": "{NAME}",
                "License": "GPL-3.0-or-later",
                "Version": "0.1"
            }},
            "X-Plasma-API-Minimum-Version": "6.0"
        }}
        """)

# ================================================================ start button
def start_button():
    """Green Start button used as Kicker's custom button image (drawn from scratch)."""
    W, H = 100, PANEL_H
    defs = (lingrad("sg", [(0, "#8ED68A"), (.07, "#5DB957"), (.16, "#41A43D"), (.5, "#3A9A39"),
                           (.78, "#348E35"), (.92, "#2B7C2D"), (1, "#1E5E22")])
            + '<radialGradient id="gl" cx=".35" cy="0" r=".6" fx=".35" fy="0">'
              '<stop offset="0" stop-color="#FFFFFF" stop-opacity=".35"/>'
              '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>')
    shape = f"M0,0 H{W-15} C{W-6},0 {W},{H*.2} {W},{H/2} C{W},{H*.8} {W-6},{H} {W-15},{H} H0 Z"

    def pane(x, y, col):  # one waving pane, 8x7
        return (f'<path d="M{x},{y+1} C{x+2.5},{y-.6} {x+5},{y+1.6} {x+8},{y+.2} L{x+8},{y+7.2} '
                f'C{x+5},{y+8.6} {x+2.5},{y+6.4} {x},{y+8} Z" fill="{col}" stroke="#0B2E0B" '
                f'stroke-width=".7" stroke-linejoin="round"/>'
                f'<path d="M{x+1},{y+1.6} C{x+3},{y+.6} {x+5},{y+2} {x+7},{y+1.2}" stroke="#FFFFFF" '
                f'stroke-opacity=".45" stroke-width=".8" fill="none"/>')
    flag = (pane(0, 0, "#F0582A") + pane(9, -.6, "#7DC12B")
            + pane(0, 9, "#1E8FE6") + pane(9, 8.4, "#FFC21B"))
    trail = "".join(f'<rect x="{x}" y="{y}" width="1.6" height="1.6" fill="{c}" opacity="{o}"/>'
                    for x, y, c, o in ((-3, 3, "#F0582A", .8), (-5.5, 4.5, "#F0582A", .5),
                                       (-3, 12, "#1E8FE6", .8), (-5.5, 13.5, "#1E8FE6", .5)))
    font = 'font-family="Franklin Gothic Medium, Trebuchet MS, Tahoma, DejaVu Sans, sans-serif"'
    body = (f'<path d="{shape}" fill="url(#sg)"/>'
            f'<path d="{shape}" fill="url(#gl)"/>'
            f'<path d="M0,.5 H{W-15} C{W-6.5},.5 {W-1.5},{H*.2} {W-1.5},{H/2}" stroke="#B9EBB4" '
            f'stroke-opacity=".7" fill="none"/>'
            f'<path d="M{W-.6},{H/2} C{W-.6},{H*.8} {W-6},{H-.6} {W-15},{H-.6} H0" stroke="#174A19" fill="none" stroke-width="1.2"/>'
            f'<path d="M{W-2.5},{H*.35} C{W-2},{H*.6} {W-5},{H-3} {W-14},{H-2.6}" stroke="#2A6E2C" fill="none"/>'
            f'<g transform="translate(9,6.2) skewX(-8)">{trail}{flag}</g>'
            f'<text x="32.5" y="21.6" {font} font-size="18.5" font-style="italic" font-weight="bold" '
            f'fill="#163F17" fill-opacity=".85">start</text>'
            f'<text x="31.5" y="20.6" {font} font-size="18.5" font-style="italic" font-weight="bold" '
            f'fill="#FFFFFF">start</text>')
    w(f"plasma/look-and-feel/org.local.{ID}.desktop/contents/start-button.svg", svg(W, H, body, defs))
    if luna_assets.available():
        luna_assets.start_button(OUT / f"plasma/look-and-feel/org.local.{ID}.desktop/contents/start-button.png")


# ================================================================ global theme
def global_theme():
    lnf = f"org.local.{ID}.desktop"
    base = f"plasma/look-and-feel/{lnf}"
    img = Path.home() / ".local/share" / base / "contents" / (
        "start-button.png" if luna_assets.available() else "start-button.svg")
    w(f"{base}/metadata.json", f"""
        {{
            "KPackageStructure": "Plasma/LookAndFeel",
            "KPlugin": {{
                "Authors": [{{ "Name": "local" }}],
                "Category": "Plasma Look And Feel",
                "Description": "Windows {NAME[3:]}: window borders, taskbar, widgets and Start button",
                "Id": "{lnf}",
                "Name": "{NAME}",
                "License": "GPL-3.0-or-later",
                "Version": "0.1"
            }},
            "X-Plasma-APIVersion": "2",
            "X-Plasma-MainScript": "defaults"
        }}
        """)
    w(f"{base}/contents/defaults", f"""
        [kdeglobals][KDE]
        widgetStyle=kvantum

        [kdeglobals][General]
        ColorScheme={SCHEME}

        [plasmarc][Theme]
        name={ID}

        [kdeglobals][Icons]
        Theme=xp-luna

        [kdeglobals][Sounds]
        Theme=xp-luna

        [kcminputrc][Mouse]
        cursorTheme=xp-luna-cursors

        [Wallpaper]
        Image=XPBliss

        [kwinrc][org.kde.kdecoration2]
        library=org.kde.kwin.aurorae
        theme=__aurorae__svg__{ID}
        """)
    # XP taskbar: Start menu | labelled tasks | tray | clock
    if luna_assets.available():
        start_js = (f'var start = panel.addWidget("org.local.xpstartmenu");\n'
                    f'        start.globalShortcut = "Alt+F1";\n'
                    f'        start.currentConfigGroup = ["General"];\n'
                    f'        start.writeConfig("variant", "{V}");')
    else:   # no XP disc: plain application menu with the drawn Start button
        start_js = (f'var start = panel.addWidget("org.kde.plasma.kicker");\n'
                    f'        start.globalShortcut = "Alt+F1";\n'
                    f'        start.currentConfigGroup = ["General"];\n'
                    f'        start.writeConfig("useCustomButtonImage", true);\n'
                    f'        start.writeConfig("customButtonImage", "{img}");')
    w(f"{base}/contents/layouts/org.kde.plasma.desktop-layout.js", f"""
        var desktopsArray = desktopsForActivity(currentActivity());
        for (var j = 0; j < desktopsArray.length; j++) {{
            desktopsArray[j].wallpaperPlugin = "org.kde.image";
        }}

        var panel = new Panel;
        panel.location = "bottom";
        panel.height = 30;
        try {{ panel.floating = false; }} catch (e) {{}}
        try {{ panel.lengthMode = "fill"; }} catch (e) {{}}

        {start_js}

        var tasks = panel.addWidget("org.kde.plasma.taskmanager");
        tasks.currentConfigGroup = ["General"];
        tasks.writeConfig("launchers", "");
        tasks.writeConfig("maxStripes", 1);
        tasks.writeConfig("groupingStrategy", 0);
        tasks.writeConfig("showToolTips", true);

        panel.addWidget("org.kde.plasma.systemtray");
        var clock = panel.addWidget("org.kde.plasma.digitalclock");
        clock.currentConfigGroup = ["Appearance"];
        clock.writeConfig("showDate", false);
        clock.writeConfig("autoFontAndSize", false);
        clock.writeConfig("fontFamily", "Tahoma");
        clock.writeConfig("fontSize", 8);
        clock.writeConfig("fontWeight", 400);
        clock.writeConfig("use24hFormat", 0);
        """)


def optional(what, fn, *args):
    """Parts that need files some XP discs do not have: warn and carry on."""
    try:
        fn(*args)
    except FileNotFoundError as e:
        print(f"warning: skipped {what} ({Path(e.filename).name if e.filename else e} not on this disc)", file=sys.stderr)


SCREEN_W = 1920


def welcome_screens():
    """Login screen (SDDM), lock-screen wallpaper and splash, all from logonui.exe's Welcome screen."""
    import subprocess, tempfile
    sddm = OUT / "sddm/xp-luna"
    shutil.copytree(ROOT / "templates/sddm", sddm, dirs_exist_ok=True)
    luna_assets.welcome_images(sddm / "images")
    luna_assets.fonts(sddm / "fonts")
    with tempfile.TemporaryDirectory() as td:     # lock-screen wallpaper: render offscreen
        shutil.copy(ROOT / "templates/lockbg/LockBg.qml", td)
        luna_assets.welcome_images(Path(td) / "images")
        img = OUT / "wallpapers/XPWelcome/contents/images/1920x1080.png"
        img.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([sys.executable, str(ROOT / "tools/qml_shot.py"), str(Path(td) / "LockBg.qml"), str(img)],
                           capture_output=True)
        if r.returncode or not img.exists():
            print("warning: could not render the lock-screen background (python3-pyqt6 QtQuick missing?)",
                  file=sys.stderr)
            shutil.rmtree(OUT / "wallpapers/XPWelcome", ignore_errors=True)
        else:
            (OUT / "wallpapers/XPWelcome/metadata.json").write_text(
                '{ "KPlugin": { "Id": "XPWelcome", "Name": "XP Welcome", "Authors": [{"Name": "local"}] } }\n')
    for v in VARIANTS:     # the Welcome splash is blue in every XP colour scheme
        lnf = OUT / f"plasma/look-and-feel/org.local.xp-luna-{v}.desktop/contents"
        shutil.copytree(ROOT / "templates/splash", lnf / "splash", dirs_exist_ok=True)
        luna_assets.welcome_images(lnf / "splash" / "images")


if __name__ == "__main__":
    SCREEN_W = screen_width()
    if OUT.exists():
        shutil.rmtree(OUT)
    sm = OUT / "plasma/plasmoids/org.local.xpstartmenu"
    for v in VARIANTS:
        set_variant(v)
        color_scheme(); aurorae(); plasma_style(); start_button()
        global_theme()
        kvantum.build(OUT / "Kvantum", SCHEME, {"#316AC5": P["select"], "#ECE9D8": P["window"]})
        if luna_assets.available():
            luna_assets.start_menu_assets(sm / "contents/images" / v)
    set_variant("blue")
    if luna_assets.available():
        shutil.copytree(ROOT / "templates/xpstartmenu", sm, dirs_exist_ok=True)
        optional("cursors", luna_assets.cursors, OUT / "icons/xp-luna-cursors")
        optional("icons", luna_assets.icons, OUT / "icons/xp-luna")
        optional("sounds", luna_assets.sounds, OUT / "sounds/xp-luna")
        optional("fonts", luna_assets.fonts, OUT / "fonts/xp-luna")
        optional("Bliss wallpaper", luna_assets.wallpaper, OUT / "wallpapers/XPBliss")
        optional("Welcome screens", welcome_screens)
    for p in sorted(OUT.rglob("*")):
        if p.is_file() and "/images/" not in str(p):
            print(p.relative_to(OUT))
