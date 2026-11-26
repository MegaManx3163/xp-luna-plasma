"""Kvantum widget theme (buttons, checkboxes, scrollbars, tabs...) in XP Luna style.

Kvantum element naming: frames are  <el>-<state>-<part>  (part = top, bottom, left,
right, topleft, ...), interiors are  <el>-<state>,  indicators  <el>-<state>.
States: normal, focused (hover), pressed, toggled, disabled.
Scrollbar/slider/progress elements are drawn horizontally; Kvantum rotates them.
"""
from pathlib import Path
import raster

STATES = ["normal", "focused", "pressed", "toggled", "disabled"]
PARTS = ["topleft", "top", "topright", "left", "right", "bottomleft", "bottom", "bottomright"]


class Sheet:
    def __init__(self):
        self.defs, self.body, self.n = [], [], 0
        self.frames = []
        self.real = {}          # element name -> (PIL image, (l, r, t, b)) or PIL image for icons
        self.x, self.y, self.rowh = 0, 0, 0

    def gid(self):
        self.n += 1
        return f"g{self.n}"

    def lin(self, stops, vertical=True):
        g = self.gid()
        x2, y2 = (0, 1) if vertical else (1, 0)
        s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
        self.defs.append(f'<linearGradient id="{g}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>')
        return f"url(#{g})"

    def rad(self, stops, cx=.5, cy=.5, r=.5, fx=None, fy=None):
        g = self.gid()
        fx = cx if fx is None else fx
        fy = cy if fy is None else fy
        s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
        self.defs.append(f'<radialGradient id="{g}" cx="{cx}" cy="{cy}" r="{r}" fx="{fx}" fy="{fy}">{s}</radialGradient>')
        return f"url(#{g})"

    def place(self, w, h):
        if self.x + w > 1200:
            self.x, self.y, self.rowh = 0, self.y + self.rowh + 6, 0
        x, y = self.x, self.y
        self.x += w + 6
        self.rowh = max(self.rowh, h)
        return x, y

    def real_frame(self, name, im, m, interior=True):
        import luna_assets as L
        l, r, t, b = m
        w, h = im.size
        x, y = self.place(w, h)
        cols = [(0, l, "left"), (l, w - r, ""), (w - r, w, "right")]
        rows = [(0, t, "top"), (t, h - b, ""), (h - b, h, "bottom")]
        for y0, y1, rn in rows:
            for x0, x1, cn in cols:
                part = rn + cn
                if (not part and not interior) or x1 <= x0 or y1 <= y0:
                    continue
                eid = f"{name}-{part}" if part else name
                self.body.append(L.image_el(eid, im.crop((x0, y0, x1, y1)), x + x0, y + y0))

    def frame(self, name, w, h, c, draw, interior=True):
        """9-slice element: draw(x, y) returns the full shape positioned at x,y."""
        if name in self.real:
            im, m = self.real[name]
            return self.real_frame(name, im, m, interior)
        x, y = self.place(w, h)
        shape = draw(x, y)
        rects = {
            "topleft": (x, y, c, c), "top": (x + c, y, w - 2 * c, c), "topright": (x + w - c, y, c, c),
            "left": (x, y + c, c, h - 2 * c), "right": (x + w - c, y + c, c, h - 2 * c),
            "bottomleft": (x, y + h - c, c, c), "bottom": (x + c, y + h - c, w - 2 * c, c),
            "bottomright": (x + w - c, y + h - c, c, c),
            "": (x + c, y + c, w - 2 * c, h - 2 * c),
        }
        parts = [(f"{name}-{p}" if p else name, *r) for p, r in rects.items() if p or interior]
        self.frames.append((shape, parts))

    def icon(self, name, w, h, draw):
        if name in self.real:
            import luna_assets as L
            im = self.real[name]
            x, y = self.place(*im.size)
            self.body.append(L.image_el(name, im, x, y))
            return
        x, y = self.place(w, h)
        self.body.append(f'<g id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}" '
                         f'fill="#000" fill-opacity="0"/>{draw(x, y)}</g>')

    def svg(self):
        H = self.y + self.rowh + 6
        imgs = raster.slices("".join(self.defs), self.frames, 1200, H)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="1200" height="{H}" viewBox="0 0 1200 {H}">'
                f'<defs>{"".join(self.defs)}</defs>\n' + "\n".join(self.body) + "\n" + imgs + "\n</svg>\n")


def luna_overrides(S):
    import luna_assets as L
    from PIL import Image
    if not L.available():
        return
    R = S.real
    st4 = {"normal": 0, "focused": 1, "pressed": 2, "toggled": 2, "disabled": 3}

    def fr(part, n):
        return L.frames(L.part(part), n)

    btn = fr("BUTTON", 5)
    for st, i in st4.items():
        R[f"button-{st}"] = (btn[i], (3, 3, 3, 3))
    tb = fr("TOOLBARBUTTONS", 6)
    for st, i in {"focused": 1, "pressed": 2, "toggled": 4}.items():
        R[f"tbutton-{st}"] = (tb[i], (3, 3, 3, 3))
    cb = fr("CHECKBOX13", 12)
    rb = fr("RADIOBUTTON13", 8)
    for st, i in st4.items():
        if st == "toggled":
            i = 0
        R[f"checkbox-{st}"] = cb[i]
        R[f"checkbox-checked-{st}"] = cb[4 + i]
        R[f"checkbox-tristate-{st}"] = cb[8 + i]
        R[f"item-checkbox-{st}"] = cb[i]
        R[f"item-checkbox-checked-{st}"] = cb[4 + i]
        R[f"item-checkbox-tristate-{st}"] = cb[8 + i]
        R[f"radio-{st}"] = rb[i]
        R[f"radio-checked-{st}"] = rb[4 + i]
    arrows = fr("SCROLLARROWS", 16)
    glyphs = fr("SCROLLARROWGLYPHS", 16)
    for d, (dr) in enumerate(("up", "down", "left", "right")):
        for st, i in st4.items():
            im = arrows[d * 4 + i].copy()
            g = glyphs[d * 4 + i]
            im.alpha_composite(g, ((17 - g.size[0]) // 2, (17 - g.size[1]) // 2))
            R[f"sbarrow-{dr}-{st}"] = im
    thumb = fr("SCROLLTHUMBVERTICAL", 4)
    grip = fr("SCROLLTHUMBGRIPPERVERTICAL", 4)
    shaft = fr("SCROLLSHAFTVERTICAL", 4)
    for st, i in st4.items():
        t = Image.new("RGBA", (17, thumb[i].size[1]))
        t.alpha_composite(thumb[i], (1, 0))
        R[f"scrollbarslider-{st}"] = (t, (3, 3, 3, 3))
        R[f"grip-{st}"] = grip[i]
        R[f"sgroove-{st}"] = (shaft[0], (1, 1, 1, 1))
    combo, cglyph = fr("COMBOBUTTON", 4), fr("COMBOBUTTONGLYPH", 4)
    for st, i in st4.items():
        im = combo[i].copy()
        g = cglyph[i]
        im.alpha_composite(g, ((im.size[0] - g.size[0]) // 2, (im.size[1] - g.size[1]) // 2))
        R[f"cbarrow-down-{st}"] = im
    tab = fr("TABITEM", 5)
    for st, i in {"normal": 0, "focused": 1, "toggled": 2, "pressed": 2, "disabled": 3}.items():
        R[f"tab-{st}"] = (tab[i], (4, 4, 4, 1))
    R["tabframe-normal"] = (L.part("TABPANEEDGE"), (2, 4, 2, 4))
    track = L.part("PROGRESSTRACK")
    for st in st4:
        R[f"progress-{st}"] = (track, (3, 3, 3, 3))
    for st in ("normal", "disabled"):
        R[f"progress-pattern-{st}"] = L.part("PROGRESSCHUNK")
    hd = fr("LISTVIEWHEADER", 5)
    for st, i in {"normal": 0, "focused": 1, "pressed": 2, "toggled": 0, "disabled": 0}.items():
        R[f"header-{st}"] = (hd[i], (3, 3, 3, 4))
    th = fr("TRACKBARRIGHT13", 5)
    for st, i in {"normal": 0, "focused": 1, "pressed": 2, "toggled": 0, "disabled": 4}.items():
        R[f"slidercursor-{st}"] = th[i]


def build(out: Path, name="XPLunaBlue", recolor=None):
    S = Sheet()
    luna_overrides(S)

    # ------------------------------------------------------------ push button
    def button(st):
        def d(x, y, w=40, h=24):
            if st in ("pressed", "toggled"):
                fill, stroke = S.lin([(0, "#CDCAC3"), (.25, "#E3E2DA"), (1, "#F0EFEA")]), "#003C74"
            elif st == "disabled":
                fill, stroke = "#F5F4EA", "#C9C7BA"
            else:
                fill, stroke = S.lin([(0, "#FFFFFF"), (.6, "#F4F3EE"), (.9, "#E5E3D9"), (1, "#D6D0C5")]), "#003C74"
            s = f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="3" fill="{fill}" stroke="{stroke}"/>'
            if st == "focused":
                ring = S.lin([(0, "#FFF0CF"), (.3, "#F9C35D"), (1, "#E59700")])
                s += f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="1.5" fill="none" stroke="{ring}" stroke-width="2"/>'
            return s
        return d
    for st in STATES:
        S.frame(f"button-{st}", 40, 24, 3, button(st))

    # ------------------------------------------------------------ toolbar button (flat until hover)
    def tbutton(st):
        def d(x, y, w=30, h=24):
            if st == "focused":
                return (f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="3" stroke="#CECEC3" '
                        f'fill="{S.lin([(0, "#FFFFFF"), (1, "#EBEAE2")])}"/>')
            if st in ("pressed", "toggled"):
                return (f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="3" stroke="#9D9D92" '
                        f'fill="{S.lin([(0, "#D8D6CC"), (1, "#EDECE6")])}"/>')
            return ""
        return d
    for st in STATES:
        S.frame(f"tbutton-{st}", 30, 24, 3, tbutton(st))

    # ------------------------------------------------------------ line edit / sunken view frame
    def edit(st, border="#7F9DB9", bg="#FFFFFF"):
        def d(x, y, w=30, h=20):
            b, f = (("#C9C7BA", "#F5F4EA") if st == "disabled" else (border, bg))
            return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" fill="{f}" stroke="{b}"/>'
        return d
    for st in STATES:
        S.frame(f"lineedit-{st}", 30, 20, 2, edit(st))
        S.frame(f"common-{st}", 30, 20, 2, edit(st, bg="none"), interior=False)
        S.frame(f"group-{st}", 30, 30, 5, lambda x, y: f'<rect x="{x+.5}" y="{y+.5}" width="29" height="29" '
                                                       f'rx="4" fill="none" stroke="#D0D0BF"/>', interior=False)

    # ------------------------------------------------------------ light-blue XP scroll / spin / combo button
    def sbtn(st):
        def d(x, y, w=17, h=17):
            fills = {
                "normal": ([(0, "#E5EDFE"), (.5, "#CBDAFC"), (1, "#B6CBF8")], "#ACC4F7"),
                "focused": ([(0, "#FDFFFF"), (.5, "#DCE7FF"), (1, "#C9DAFD")], "#9DB7F5"),
                "pressed": ([(0, "#9DB7F5"), (1, "#AEC5F7")], "#8AA9EC"),
                "toggled": ([(0, "#9DB7F5"), (1, "#AEC5F7")], "#8AA9EC"),
                "disabled": ([(0, "#F3F2EC"), (1, "#EEEDE5")], "#E0DFD5"),
            }[st]
            return (f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="2.5" '
                    f'fill="{S.lin(fills[0], vertical=False)}" stroke="{fills[1]}"/>'
                    f'<rect x="{x+1.5}" y="{y+1.5}" width="{w-3}" height="{h-3}" rx="1.5" fill="none" '
                    f'stroke="#FFFFFF" stroke-opacity=".55"/>')
        return d
    for st in STATES:
        S.frame(f"sbtn-{st}", 17, 17, 3, sbtn(st))
        # scrollbar slider = same look, horizontal gradient becomes vertical after rotation
        S.frame(f"scrollbarslider-{st}", 17, 30, 3, lambda x, y, st=st: sbtn(st)(x, y, 17, 30))
        S.frame(f"sgroove-{st}", 17, 17, 1,
                lambda x, y: f'<rect x="{x}" y="{y}" width="17" height="17" '
                             f'fill="{S.lin([(0, "#EEEDE5"), (.15, "#F7F6F1"), (.85, "#F7F6F1"), (1, "#EEEDE5")])}"/>')

    # grip on the scrollbar thumb (horizontal bar -> vertical lines)
    for st in STATES:
        S.icon(f"grip-{st}", 8, 8, lambda x, y, st=st: "".join(
            f'<rect x="{x}" y="{y+i*2}" width="8" height="1" fill="#EEF4FE"/>'
            f'<rect x="{x}" y="{y+i*2+1}" width="8" height="1" fill="{"#8CB0F8" if st != "disabled" else "#D0CFC6"}"/>'
            for i in range(4)))

    # ------------------------------------------------------------ arrows
    def tri(direction, col):
        pts = {"down": "1,3 9,3 5,7", "up": "1,7 9,7 5,3", "left": "7,1 7,9 3,5", "right": "3,1 3,9 7,5"}[direction]
        return lambda x, y: (f'<polygon transform="translate({x},{y})" points="{pts}" fill="{col}"/>')

    def chevron(direction, col):
        p = {"down": "M2,3.5 L5,6.5 L8,3.5", "up": "M2,6.5 L5,3.5 L8,6.5",
             "left": "M6.5,2 L3.5,5 L6.5,8", "right": "M3.5,2 L6.5,5 L3.5,8"}[direction]
        return lambda x, y: (f'<path transform="translate({x},{y})" d="{p}" fill="none" stroke="{col}" '
                             f'stroke-width="2" stroke-linecap="square"/>')

    for dr in ("up", "down", "left", "right"):
        for st in STATES:
            dis = st == "disabled"
            S.icon(f"arrow-{dr}-{st}", 10, 10, tri(dr, "#A3A3A3" if dis else "#000000"))
            S.icon(f"flat-arrow-{dr}-{st}", 10, 10, tri(dr, "#A3A3A3" if dis else "#000000"))
            S.icon(f"sarrow-{dr}-{st}", 10, 10, chevron(dr, "#C0C8D8" if dis else "#4D6185"))
            S.icon(f"tree-{dr}-{st}", 10, 10, tri(dr, "#A3A3A3" if dis else "#4D4D4D"))

    # complete 17x17 XP scroll buttons used as indicators (Kvantum paints no arrow-button background)
    for dr in ("up", "down", "left", "right"):
        for st in STATES:
            col = "#C0C8D8" if st == "disabled" else "#4D6185"
            S.icon(f"sbarrow-{dr}-{st}", 17, 17, lambda x, y, st=st, dr=dr, col=col:
                   sbtn(st)(x, y) + chevron(dr, col)(x + 3.5, y + 3.5))

    for st in STATES:
        S.icon(f"cbarrow-down-{st}", 17, 17, lambda x, y, st=st: sbtn(st)(x, y) + chevron("down", "#4D6185")(x + 3.5, y + 3.5))

    # tree +/- boxes and spin plus/minus
    def pm(sign, box=True):
        def d(x, y):
            s = (f'<rect x="{x+.5}" y="{y+.5}" width="8" height="8" fill="{S.lin([(0, "#FFFFFF"), (1, "#C6C5BC")])}" '
                 f'stroke="#7898B5"/>') if box else ""
            s += f'<rect x="{x+2}" y="{y+4}" width="5" height="1" fill="#000"/>'
            if sign == "plus":
                s += f'<rect x="{x+4}" y="{y+2}" width="1" height="5" fill="#000"/>'
            return s
        return d
    for sign in ("plus", "minus"):
        for st in STATES:
            S.icon(f"tree-{sign}-{st}", 9, 9, pm(sign))
            S.icon(f"sarrow-{sign}-{st}", 9, 9, pm(sign, box=False))
            S.icon(f"arrow-{sign}-{st}", 9, 9, pm(sign, box=False))

    # ------------------------------------------------------------ checkbox / radio (13 px)
    def box_bg(st):
        if st == "pressed":
            return S.lin([(0, "#B0B0A7"), (1, "#E3E1D2")], vertical=True)
        if st == "disabled":
            return "#FFFFFF"
        return S.lin([(0, "#DCDCD7"), (1, "#FFFFFF")], vertical=True)

    def checkbox(st, mark):
        def d(x, y):
            border = "#CAC8BB" if st == "disabled" else "#1C5180"
            s = f'<rect x="{x+.5}" y="{y+.5}" width="12" height="12" fill="{box_bg(st)}" stroke="{border}"/>'
            if st == "focused":
                s += (f'<rect x="{x+2}" y="{y+2}" width="9" height="9" fill="none" stroke-width="2" '
                      f'stroke="{S.lin([(0, "#FFF0CF"), (1, "#F8B33F")])}"/>')
            col = "#CAC8BB" if st == "disabled" else "#21A121"
            if mark == "checked":
                s += f'<path d="M{x+3},{y+6} l2.5,2.5 l4.5,-4.5" fill="none" stroke="{col}" stroke-width="2"/>'
            elif mark == "tristate":
                s += f'<rect x="{x+3}" y="{y+3}" width="7" height="7" fill="{col}"/>'
            return s
        return d

    def radio(st, mark):
        def d(x, y):
            border = "#CAC8BB" if st == "disabled" else "#1C5180"
            s = f'<circle cx="{x+6.5}" cy="{y+6.5}" r="6" fill="{box_bg(st)}" stroke="{border}"/>'
            if st == "focused":
                s += (f'<circle cx="{x+6.5}" cy="{y+6.5}" r="4.5" fill="none" stroke-width="2" '
                      f'stroke="{S.lin([(0, "#FFF0CF"), (1, "#F8B33F")])}"/>')
            if mark == "checked":
                col = "#CAC8BB" if st == "disabled" else S.rad([(0, "#A2F09E"), (.5, "#3BC73B"), (1, "#1D961D")], .4, .4, .6)
                s += f'<circle cx="{x+6.5}" cy="{y+6.5}" r="2.6" fill="{col}"/>'
            return s
        return d

    for st in STATES:
        for mark, pre in (("", ""), ("checked", "checked-"), ("tristate", "tristate-")):
            S.icon(f"checkbox-{pre}{st}", 13, 13, checkbox(st, mark))
            S.icon(f"item-checkbox-{pre}{st}", 13, 13, checkbox(st, mark))
            if mark != "tristate":
                S.icon(f"radio-{pre}{st}", 13, 13, radio(st, mark))

    # ------------------------------------------------------------ tabs (top orientation)
    def tab(st):
        def d(x, y, w=40, h=24):
            if st == "disabled":
                fill = "#F5F4EA"
            elif st == "toggled":
                fill = "#FCFCFE"
            else:
                fill = S.lin([(0, "#FFFFFF"), (1, "#ECEBE6")])
            s = (f'<path d="M{x+.5},{y+h} V{y+3.5} Q{x+.5},{y+.5} {x+3.5},{y+.5} H{x+w-3.5} '
                 f'Q{x+w-.5},{y+.5} {x+w-.5},{y+3.5} V{y+h}" fill="{fill}" stroke="#919B9C"/>')
            if st in ("toggled", "focused", "pressed"):
                top = "#FFC73C" if st != "toggled" else "#E68B2C"
                s += (f'<path d="M{x+.5},{y+3.5} Q{x+.5},{y+.5} {x+3.5},{y+.5} H{x+w-3.5} Q{x+w-.5},{y+.5} '
                      f'{x+w-.5},{y+3.5} Z" fill="{top}"/>'
                      f'<rect x="{x+1}" y="{y+2}" width="{w-2}" height="1" fill="#FFC73C"/>')
            return s
        return d
    for st in STATES:
        S.frame(f"tab-{st}", 40, 24, 4, tab(st))
    S.frame("tabframe-normal", 30, 30, 3, lambda x, y: f'<rect x="{x+.5}" y="{y+.5}" width="29" height="29" '
                                                      f'fill="#FCFCFE" stroke="#919B9C"/>', interior=True)
    for st in STATES:
        S.icon(f"tab-close-{st}" if st != "toggled" else "tab-close-toggled", 12, 12,
               lambda x, y, st=st: (f'<rect x="{x+.5}" y="{y+.5}" width="11" height="11" rx="2" '
                                    f'fill="{"#E5765A" if st in ("focused", "pressed") else "none"}"/>'
                                    f'<path d="M{x+3.5},{y+3.5} l5,5 m0,-5 l-5,5" stroke="'
                                    f'{"#FFFFFF" if st in ("focused", "pressed") else "#7A7A72"}" stroke-width="1.6"/>'))

    # ------------------------------------------------------------ progress bar: green chunks
    for st in STATES:
        S.frame(f"progress-{st}", 30, 16, 3,
                lambda x, y: f'<rect x="{x+.5}" y="{y+.5}" width="29" height="15" rx="3" fill="#FFFFFF" stroke="#686868"/>')
    chunk = lambda x, y: (f'<rect x="{x}" y="{y}" width="8" height="12" '
                          f'fill="{S.lin([(0, "#ACEDAD"), (.2, "#71DB72"), (.5, "#2ED330"), (.8, "#28C228"), (1, "#5FD55F")])}"/>')
    for st in ("normal", "disabled"):
        S.icon(f"progress-pattern-{st}", 10, 12, chunk)

    # ------------------------------------------------------------ slider: groove + thumb
    for st in STATES:
        S.frame(f"slider-{st}", 30, 4, 1,
                lambda x, y: (f'<rect x="{x}" y="{y}" width="30" height="4" fill="#F2F1EC"/>'
                              f'<path d="M{x+.5},{y+3.5} V{y+.5} H{x+29.5}" stroke="#9D9C99" fill="none"/>'
                              f'<path d="M{x+.5},{y+3.5} H{x+29.5} V{y+.5}" stroke="#FFFFFF" fill="none"/>'))
    for st in STATES:
        under = {"focused": "#F8B33F", "pressed": "#E59700", "disabled": "#CAC8BB"}.get(st, "#21A121")
        # drawn pointing right; Kvantum rotates it so it points down on horizontal sliders
        S.icon(f"slidercursor-{st}", 21, 11, lambda x, y, under=under: (
            f'<path d="M{x+2},{y+.5} Q{x+.5},{y+.5} {x+.5},{y+2} V{y+9} Q{x+.5},{y+10.5} {x+2},{y+10.5} '
            f'H{x+15} L{x+20.5},{y+5.5} L{x+15},{y+.5} Z" fill="{S.lin([(0, "#FFFFFF"), (1, "#E6E5DE")])}" '
            f'stroke="#949496"/><path d="M{x+15},{y+1.5} L{x+19},{y+5.5} L{x+15},{y+9.5}" fill="none" '
            f'stroke="{under}" stroke-width="2"/>'))

    # ------------------------------------------------------------ menus, menubar, items, header, tooltip
    S.frame("menu-normal", 30, 30, 2, lambda x, y: f'<rect x="{x+.5}" y="{y+.5}" width="29" height="29" '
                                                  f'fill="#FFFFFF" stroke="#ACA899"/>')
    for st in STATES:
        hl = st in ("focused", "pressed", "toggled")
        S.frame(f"menuitem-{st}", 30, 20, 2, lambda x, y, hl=hl: (
            f'<rect x="{x}" y="{y}" width="30" height="20" fill="{"#316AC5" if hl else "none"}"/>'))
        S.frame(f"menubaritem-{st}", 30, 20, 2, lambda x, y, hl=hl: (
            f'<rect x="{x}" y="{y}" width="30" height="20" fill="{"#316AC5" if hl else "none"}"/>'))
        S.frame(f"itemview-{st}", 30, 20, 2, lambda x, y, st=st: {
            "focused": f'<rect x="{x}" y="{y}" width="30" height="20" fill="#E0EAF9"/>',
            "pressed": f'<rect x="{x}" y="{y}" width="30" height="20" fill="#316AC5"/>',
            "toggled": f'<rect x="{x}" y="{y}" width="30" height="20" fill="#316AC5"/>',
        }.get(st, ""))
        S.frame(f"header-{st}", 30, 22, 3, lambda x, y, st=st: (
            f'<rect x="{x}" y="{y}" width="30" height="22" fill="{S.lin([(0, "#FFFFFF"), (1, "#EBEADB")]) if st != "pressed" else "#DEDFD8"}"/>'
            f'<rect x="{x}" y="{y+19}" width="30" height="3" fill="{ {"focused": "#F9B119"}.get(st, "#E2DED0")}"/>'
            f'<rect x="{x+28}" y="{y+3}" width="1" height="15" fill="#C7C5B2"/>'
            f'<rect x="{x+29}" y="{y+3}" width="1" height="15" fill="#FFFFFF"/>'))
    S.frame("menubar-normal", 30, 20, 1, lambda x, y: f'<rect x="{x}" y="{y}" width="30" height="20" fill="#ECE9D8"/>')
    S.frame("toolbar-normal", 30, 20, 1, lambda x, y: (f'<rect x="{x}" y="{y}" width="30" height="20" fill="#ECE9D8"/>'
                                                       f'<rect x="{x}" y="{y+19}" width="30" height="1" fill="#D8D2BD"/>'))
    S.frame("tooltip-normal", 30, 20, 2, lambda x, y: f'<rect x="{x+.5}" y="{y+.5}" width="29" height="19" '
                                                     f'fill="#FFFFE1" stroke="#000000"/>')
    # dotted focus rectangle
    for part, (w, h) in (("top", (8, 1)), ("bottom", (8, 1)), ("left", (1, 8)), ("right", (1, 8))):
        S.icon(f"focus-{part}", w, h, lambda x, y, w=w, h=h: "".join(
            f'<rect x="{x+(i if w > 1 else 0)}" y="{y+(i if h > 1 else 0)}" width="1" height="1" fill="#000"/>'
            for i in range(0, max(w, h), 2)))
    for corner in ("topleft", "topright", "bottomleft", "bottomright"):
        S.icon(f"focus-{corner}", 1, 1, lambda x, y: f'<rect x="{x}" y="{y}" width="1" height="1" fill="#000"/>')

    # grips
    dots = lambda pts: (lambda x, y: "".join(
        f'<rect x="{x+a+1}" y="{y+b+1}" width="2" height="2" fill="#FFFFFF"/>'
        f'<rect x="{x+a}" y="{y+b}" width="2" height="2" fill="#B5B2A1"/>' for a, b in pts))
    S.icon("resize-grip-normal", 12, 12, dots([(9, 1), (5, 5), (9, 5), (1, 9), (5, 9), (9, 9)]))
    for st in ("normal", "focused", "pressed"):
        S.icon(f"splitter-grip-{st}", 4, 16, dots([(0, 0), (0, 4), (0, 8), (0, 12)]))
    S.icon("toolbar-handle", 4, 16, dots([(0, 0), (0, 4), (0, 8), (0, 12)]))

    # ------------------------------------------------------------ write
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    svg_text, cfg = S.svg(), KVCONFIG.replace("comment=Windows XP Luna (Blue)", f"comment={name}")
    for a, b in (recolor or {}).items():          # variant colours (selection, window face)
        for x in (a, a.lower()):
            svg_text, cfg = svg_text.replace(x, b), cfg.replace(x, b)
    (d / f"{name}.svg").write_text(svg_text)
    (d / f"{name}.kvconfig").write_text(cfg)


KVCONFIG = """\
[%General]
author=local
comment=Windows XP Luna (Blue)
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
left_tabs=true
attach_active_tab=true
embedded_tabs=false
joined_inactive_tabs=false
mirror_doc_tabs=true
group_toolbar_buttons=false
spread_progressbar=true
composite=true
menu_shadow_depth=0
tooltip_shadow_depth=0
scroll_width=17
scroll_arrows=true
scroll_min_extent=36
transient_scrollbar=false
slider_width=4
slider_handle_width=21
slider_handle_length=11
center_toolbar_handle=true
check_size=13
textless_progressbar=false
progressbar_thickness=16
menubar_mouse_tracking=true
toolbutton_style=0
click_behavior=0
translucent_windows=false
blurring=false
popup_blurring=false
vertical_spin_indicators=true
spin_button_width=17
fill_rubberband=true
merge_menubar_with_toolbar=false
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=24
combo_as_lineedit=true
combo_menu=true
combo_focus_rect=false
inline_spin_indicators=false
inline_spin_separator=false
remove_extra_frames=false
animate_states=false
no_inactiveness=true
dialog_button_layout=0
layout_spacing=6
layout_margin=9
tree_branch_line=true
contrast=1.00
intensity=1.00
saturation=1.00

[GeneralColors]
window.color=#ECE9D8
base.color=#FFFFFF
alt.base.color=#F7F7F2
button.color=#F4F3EE
light.color=#FFFFFF
mid.light.color=#F1EFE2
dark.color=#ACA899
mid.color=#D4D0C8
highlight.color=#316AC5
inactive.highlight.color=#316AC5
tooltip.base.color=#FFFFE1
text.color=#000000
window.text.color=#000000
button.text.color=#000000
disabled.text.color=#ACA899
tooltip.text.color=#000000
highlight.text.color=#FFFFFF
link.color=#0000FF
link.visited.color=#800080
progress.indicator.text.color=#000000

[Hacks]
transparent_ktitle_label=true
transparent_dolphin_view=false
respect_darkness=false
force_size_grip=false
iconless_pushbutton=false
iconless_menu=false
transparent_arrow_button=false
single_top_toolbar=false
no_selection_tint=true
centered_forms=false
normal_default_pushbutton=true
middle_click_scroll=false
kcapacitybar_as_progressbar=true

[PanelButtonCommand]
frame=true
frame.element=button
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
interior=true
interior.element=button
indicator.element=arrow
indicator.size=9
text.normal.color=#000000
text.focus.color=#000000
text.press.color=#000000
text.toggle.color=#000000
text.disabled.color=#ACA899
text.shadow=0
text.margin.top=3
text.margin.bottom=3
text.margin.left=6
text.margin.right=6
text.iconspacing=4
frame.expansion=0
min_width=+0.3font
min_height=+0.3font

[PanelButtonTool]
inherits=PanelButtonCommand
frame.element=tbutton
interior.element=tbutton
text.margin.left=3
text.margin.right=3

[ToolbarButton]
inherits=PanelButtonTool

[Dock]
inherits=PanelButtonCommand
frame.element=common
interior=false
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[DockTitle]
inherits=PanelButtonCommand
frame=false
interior=false
text.bold=true

[IndicatorSpinBox]
inherits=PanelButtonCommand
frame.element=sbtn
interior.element=sbtn
indicator.element=sarrow
indicator.size=10
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior.element=radio

[CheckBox]
inherits=PanelButtonCommand
frame=false
interior.element=checkbox

[Focus]
inherits=PanelButtonCommand
frame=true
frame.element=focus
interior=false
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[GenericFrame]
inherits=PanelButtonCommand
frame=true
interior=false
frame.element=common
interior.element=common
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[LineEdit]
inherits=PanelButtonCommand
frame.element=lineedit
interior.element=lineedit
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
text.margin.left=2
text.margin.right=2

[DropDownButton]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=cbarrow-down
indicator.size=16
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[IndicatorArrow]
indicator.element=arrow
indicator.size=9

[ToolboxTab]
inherits=PanelButtonCommand

[Tab]
inherits=PanelButtonCommand
frame.element=tab
interior.element=tab
frame.top=4
frame.bottom=1
frame.left=4
frame.right=4
indicator.element=tab
indicator.size=12
text.margin.left=8
text.margin.right=8
text.margin.top=3
text.margin.bottom=3
focusFrame=false
min_height=1.6font

[TabFrame]
inherits=PanelButtonCommand
frame.element=tabframe
interior.element=tabframe
interior=true
frame.top=2
frame.bottom=4
frame.left=2
frame.right=4

[TreeExpander]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.size=9
indicator.element=tree

[HeaderSection]
inherits=PanelButtonCommand
frame.element=header
interior.element=header
frame.top=3
frame.bottom=4
frame.left=3
frame.right=3
indicator.element=arrow

[SizeGrip]
indicator.element=resize-grip
indicator.size=12

[Toolbar]
inherits=PanelButtonCommand
indicator.element=toolbar
indicator.size=4
frame.element=toolbar
interior.element=toolbar
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.margin=0

[Slider]
inherits=PanelButtonCommand
frame.element=slider
interior.element=slider
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[SliderCursor]
inherits=PanelButtonCommand
frame=false
interior.element=slidercursor

[Progressbar]
inherits=PanelButtonCommand
frame.element=progress
interior.element=progress
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
text.margin=0
text.bold=false

[ProgressbarContents]
inherits=PanelButtonCommand
frame=false
interior.element=progress-pattern
interior.x.patternsize=10
interior.y.patternsize=0

[ItemView]
inherits=PanelButtonCommand
frame.element=itemview
interior.element=itemview
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.margin.top=1
text.margin.bottom=1
text.margin.left=2
text.margin.right=2
text.press.color=#FFFFFF
text.toggle.color=#FFFFFF

[Splitter]
indicator.element=splitter-grip
indicator.size=16

[Scrollbar]
inherits=PanelButtonCommand
frame=false
interior=false
indicator.element=sbarrow
indicator.size=17
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[ScrollbarSlider]
inherits=PanelButtonCommand
frame.element=scrollbarslider
interior.element=scrollbarslider
frame.top=3
frame.bottom=3
frame.left=3
frame.right=3
indicator.element=grip
indicator.size=8

[ScrollbarGroove]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=sgroove

[MenuItem]
inherits=PanelButtonCommand
frame=true
frame.element=menuitem
interior.element=menuitem
indicator.element=arrow
text.focus.color=#FFFFFF
text.press.color=#FFFFFF
text.toggle.color=#FFFFFF
text.margin.top=2
text.margin.bottom=2
text.margin.left=4
text.margin.right=4
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[MenuBar]
inherits=PanelButtonCommand
frame.element=menubar
interior.element=menubar
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1

[MenuBarItem]
inherits=PanelButtonCommand
frame.element=menubaritem
interior.element=menubaritem
frame.top=1
frame.bottom=1
frame.left=1
frame.right=1
text.focus.color=#FFFFFF
text.press.color=#FFFFFF
text.toggle.color=#FFFFFF
text.margin.left=6
text.margin.right=6
text.margin.top=2
text.margin.bottom=2

[TitleBar]
inherits=PanelButtonCommand
frame=false
interior=false
text.bold=true

[ComboBox]
inherits=PanelButtonCommand
frame.element=lineedit
interior.element=lineedit
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2
indicator.element=sarrow

[Menu]
inherits=PanelButtonCommand
frame.element=menu
interior.element=menu
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[GroupBox]
inherits=GenericFrame
frame=true
frame.element=group
interior=false
frame.top=5
frame.bottom=5
frame.left=5
frame.right=5
text.normal.color=#0046D5
text.focus.color=#0046D5

[TabBarFrame]
inherits=GenericFrame
frame=false
interior=false

[ToolTip]
inherits=GenericFrame
frame.element=tooltip
interior.element=tooltip
interior=true
frame.top=2
frame.bottom=2
frame.left=2
frame.right=2

[StatusBar]
inherits=GenericFrame
frame=false
interior=false

[Window]
interior=false
"""
