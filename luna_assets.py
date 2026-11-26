"""Turn files extracted from the user's own Windows XP disc (extract_iso.py) into theme parts.

Nothing produced here may be redistributed; it is built on, and stays on, the user's machine.
Layout of ./iso-extract (override with XP_ISO_EXTRACT):
    x/           decompressed files (fonts, sounds, bliss.jpg, luna.mst, DLLs/EXEs)
    luna/        luna.msstyles bitmaps        normal{blue,homestead,metallic}.ini  theme metrics
    explorer/ logonui/ msgina/   bitmaps      u32cur/ cursors      ico/<file>/ icons
"""
import os
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
EX = Path(os.environ.get("XP_ISO_EXTRACT", ROOT / "iso-extract"))
LUNA = EX / "luna"
FONTS = EX / "x"


VARIANT = "BLUE"            # BLUE | HOMESTEAD (olive green) | METALLIC (silver)
_INI = {}


def ini(variant=None):
    """Parsed NORMAL<variant>.ini from luna.msstyles: {section_lower: {key_lower: value}}."""
    v = (variant or VARIANT).lower()
    if v not in _INI:
        d, sec = {}, None
        for line in (EX / f"normal{v}.ini").read_text(errors="ignore").splitlines():
            line = line.split(";")[0].strip()
            if line.startswith("[") and line.endswith("]"):
                sec = d.setdefault(line[1:-1].lower(), {})
            elif "=" in line and sec is not None:
                k, val = line.split("=", 1)
                sec[k.strip().lower()] = val.strip()
        _INI[v] = d
    return _INI[v]


def ini_color(section, key, variant=None, default="#000000"):
    try:
        r, g, b = (int(x) for x in ini(variant)[section.lower()][key.lower()].replace(",", " ").split()[:3])
        return "#%02X%02X%02X" % (r, g, b)
    except (KeyError, ValueError):
        return default


def available():
    return (LUNA / "luna.mst_2_BLUE_STARTBUTTON_BMP.bmp").exists()


def load_bmp(path):
    """BMP -> RGBA. 32-bit: keep (premultiplied) alpha. Palette/24-bit: magenta = transparent."""
    data = Path(path).read_bytes()
    off = struct.unpack_from("<I", data, 10)[0]
    w, h, _, bpp = struct.unpack_from("<iiHH", data, 18)
    if bpp == 32:
        flip = h > 0
        h = abs(h)
        im = Image.frombuffer("RGBA", (w, h), data[off:off + w * h * 4], "raw", "BGRA", 0, -1 if flip else 1)
        im = im.copy()
        px = im.load()
        has_alpha = any(px[x, y][3] for x in range(w) for y in range(h))
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if not has_alpha:
                    a = 0 if (r, g, b) == (255, 0, 255) else 255
                elif a and a < 255:  # un-premultiply
                    r, g, b = (min(255, c * 255 // a) for c in (r, g, b))
                px[x, y] = (r, g, b, a)
        return im
    im = Image.open(path).convert("RGBA")
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            if px[x, y][:3] == (255, 0, 255):
                px[x, y] = (0, 0, 0, 0)
    return im


def part(name):
    f = LUNA / f"luna.mst_2_{VARIANT}_{name}_BMP.bmp"
    if not f.exists():
        f = LUNA / f"luna.mst_2_BLUE_{name}_BMP.bmp"
    return load_bmp(f)


def frames(im, count, vertical=True):
    w, h = im.size
    if vertical:
        fh = h // count
        return [im.crop((0, i * fh, w, (i + 1) * fh)) for i in range(count)]
    fw = w // count
    return [im.crop((i * fw, 0, (i + 1) * fw, h)) for i in range(count)]


def nine(im, size, margins):
    """Stretch im to size using Windows SizingMargins (left, right, top, bottom)."""
    l, r, t, b = margins
    W, H = size
    w, h = im.size
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    xs = [(0, l, 0, l), (l, w - r, l, W - r), (w - r, w, W - r, W)]
    ys = [(0, t, 0, t), (t, h - b, t, H - b), (h - b, h, H - b, H)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if sx1 > sx0 and sy1 > sy0 and dx1 > dx0 and dy1 > dy0:
                out.alpha_composite(im.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST),
                                    (dx0, dy0))
    return out


def start_button(out_png, state=0, height=30, text="start"):
    """[Start::Button]  SizingMargins 6,52,13,14  ContentMargins 10,24,2,4
    Font Franklin Gothic Medium 14pt italic, white, continuous shadow (69,76,16) offset 2,2.
    The 33-row bitmap ends with 2 rows of taskbar blue; they are dropped so the green
    reaches the bottom of the screen. Width grows with the text ("iniciar" is wider)."""
    bg = frames(part("STARTBUTTON"), 3)[state]
    bg = bg.crop((0, 0, bg.size[0], bg.size[1] - 2))
    font = ImageFont.truetype(str(FONTS / "framdit.ttf"), 19)
    x0 = 33
    width = max(99, x0 + int(font.getlength(text)) + 26)
    img = nine(bg, (width, height), (6, 52, 13, 12))
    flag = load_bmp(EX / "explorer" / "explorer.exe_2_143.bmp")
    img.alpha_composite(flag, (7, (height - flag.size[1]) // 2))

    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((x0, height / 2 - 1), text, font=font, fill=(255, 255, 255, 255), anchor="lm")
    shadow = Image.new("RGBA", img.size, (69, 76, 16, 0))
    shadow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(.8)))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.alpha_composite(shadow, (2, 2))
    img.alpha_composite(sh)
    img.alpha_composite(layer)
    img.save(out_png)
    return img


# ---------------------------------------------------------------- window decoration
CAP_L, CAP_R, CAP_H, BORDER = 28, 35, 29, 4


def window_mock(active=True, maximized=False, W=120, H=80):
    """Compose the XP frame the way uxtheme does, at size W x H."""
    i = 0 if active else 1
    cap = frames(part("FRAMEMAXIMIZED" if maximized else "FRAMECAPTION"), 2)[i]
    left = frames(part("FRAMELEFT"), 2)[i]
    right = frames(part("FRAMERIGHT"), 2)[i]
    bottom = frames(part("FRAMEBOTTOM"), 2)[i]
    # transparent canvas: XP's rounded caption corners must stay see-through
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.paste((236, 233, 216, 255), (BORDER, CAP_H, W - BORDER, H - BORDER))
    img.alpha_composite(nine(cap, (W, CAP_H), (28, 35, 9, 17)), (0, 0))
    img.alpha_composite(nine(left, (BORDER, H - CAP_H - BORDER), (2, 2, 0, 0)), (0, CAP_H))
    img.alpha_composite(nine(right, (BORDER, H - CAP_H - BORDER), (2, 2, 0, 0)), (W - BORDER, CAP_H))
    img.alpha_composite(nine(bottom, (W, BORDER), (5, 5, 2, 2)), (0, H - BORDER))
    return img


def png_b64(im):
    import base64, io
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def image_el(eid, im, x, y):
    w, h = im.size
    return (f'<image id="{eid}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" '
            f'xlink:href="data:image/png;base64,{png_b64(im)}"/>')


def svg_doc(body, W, H):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n{body}\n</svg>\n')


def aurorae(outdir: Path):
    W, H = 120, 80
    L, R, T, B = CAP_L, CAP_R, CAP_H, BORDER
    els, y0 = [], 0
    for active, st in ((True, ""), (False, "-inactive")):
        m = window_mock(active, W=W, H=H)
        pre = f"decoration{st}"
        rects = {
            "topleft": (0, 0, L, T), "top": (L, 0, W - L - R, T), "topright": (W - R, 0, R, T),
            "left": (0, T, L, H - T - B), "center": (L, T, W - L - R, H - T - B), "right": (W - R, T, R, H - T - B),
            "bottomleft": (0, H - B, L, B), "bottom": (L, H - B, W - L - R, B), "bottomright": (W - R, H - B, R, B),
        }
        for k, (x, y, w, h) in rects.items():
            els.append(image_el(f"{pre}-{k}", m.crop((x, y, x + w, y + h)), x, y + y0))
        mx = window_mock(active, maximized=True, W=W, H=H)
        els.append(image_el(f"decoration-maximized{st}-center", mx.crop((L, 0, L + 3, T)), W + 10, y0))
        y0 += H + 10
    (outdir / "decoration.svg").write_text(svg_doc("\n".join(els), W + 20, y0))

    order = ["active", "hover", "pressed", "deactivated",
             "inactive", "hover-inactive", "pressed-inactive", "deactivated-inactive"]
    for name, bg, glyph in (("close", "CLOSEBUTTON", "CLOSEGLYPH"), ("minimize", "CAPTIONBUTTON", "MINIMIZEGLYPH"),
                            ("maximize", "CAPTIONBUTTON", "MAXIMIZEGLYPH"), ("restore", "CAPTIONBUTTON", "RESTOREGLYPH")):
        bgs, gls = frames(part(bg), 8), frames(part(glyph), 8)
        els = []
        for i, st in enumerate(order):
            b = bgs[i].copy()
            b.alpha_composite(gls[i], (4, 4))
            els.append(image_el(f"{st}-center", b, i * 25, 0))
        (outdir / f"{name}.svg").write_text(svg_doc("\n".join(els), 25 * 8, 21))


# ---------------------------------------------------------------- cursors (user32.dll defaults)
def load_cur(path):
    """Monochrome/colour .cur -> (RGBA image, hotspot)."""
    data = Path(path).read_bytes()
    hx, hy, size, off = struct.unpack_from("<HHII", data, 6 + 4)
    w, h2, _, bpp = struct.unpack_from("<iiHH", data, off + 4)
    h = h2 // 2
    if bpp != 1:
        im = Image.open(path).convert("RGBA")
        return im, (hx, hy)
    pal = off + 40
    xor = pal + 8
    stride = ((w + 31) // 32) * 4
    andm = xor + stride * h
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        ry = h - 1 - y
        for x in range(w):
            xb = (data[xor + ry * stride + x // 8] >> (7 - x % 8)) & 1
            ab = (data[andm + ry * stride + x // 8] >> (7 - x % 8)) & 1
            if ab and not xb:
                continue                      # transparent
            px[x, y] = (0, 0, 0, 255) if (ab or not xb) else (255, 255, 255, 255)
    return im, (hx, hy)


def with_shadow(im):
    a = im.getchannel("A")
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: v * 0.45).filter(ImageFilter.GaussianBlur(1.1)))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (2, 2))
    out.alpha_composite(im)
    return out


CURSORS = {
    100: "default left_ptr arrow top_left_arrow context-menu copy alias dnd-copy dnd-link dnd-move dnd-none "
         "default-arrow right_ptr zoom-in zoom-out",
    101: "text xterm ibeam vertical-text",
    102: "wait watch",
    103: "crosshair cross tcross cell plus diamond_cross",
    104: "up-arrow center_ptr",
    105: "nwse-resize nw-resize se-resize size_fdiag top_left_corner bottom_right_corner "
         "c7f0480ec2e5b3080ce8806bd6460204",
    106: "nesw-resize ne-resize sw-resize size_bdiag top_right_corner bottom_left_corner fcf1c3c07f1c1301b4b3c3ec7c33b3b0",
    107: "ew-resize col-resize e-resize w-resize size_hor sb_h_double_arrow left_side right_side split_h h_double_arrow "
         "028006030e0e7ebffc7f7070c0600140 14fef782d02440884392942c11205230",
    108: "ns-resize row-resize n-resize s-resize size_ver sb_v_double_arrow top_side bottom_side split_v v_double_arrow "
         "00008160000006810000408080010102 2870a09082c103050810ffdffffe0204",
    109: "move all-scroll fleur size_all grabbing closedhand dnd-move 4498f0e0c1937ffe01fd06f973665830",
    110: "not-allowed no-drop forbidden circle crossed_circle dnd-no-drop 03b6e0fcb3499374a867c041f52298f0",
    111: "progress left_ptr_watch half-busy 3ecb610c1bf2410f44200f48c40d3599 08e8e1c95fe2fc01f976f1e063a24ccd",
    112: "help question_arrow whats_this left_ptr_help 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b",
    113: "pencil draft",
    114: "pointer hand hand1 hand2 pointing_hand openhand grab e29285e634086352946a0e7090d73106 "
         "9d800788f1b08800ae810202380a0822",
}


def cursors(outdir: Path):
    import subprocess, tempfile
    cur = EX / "u32cur"
    base = outdir
    (base / "cursors").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        for rid, names in CURSORS.items():
            im, (hx, hy) = load_cur(cur / f"user32.dll_12_{rid}.cur")
            im = with_shadow(im)
            cfg = []
            for scale in (1, 2):
                s = im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST)
                p = Path(td, f"{rid}_{scale}.png")
                s.save(p)
                cfg.append(f"{32 * scale} {hx * scale} {hy * scale} {p}")
            Path(td, f"{rid}.cfg").write_text("\n".join(cfg) + "\n")
            first, *aliases = names.split()
            subprocess.run(["xcursorgen", str(Path(td, f"{rid}.cfg")), str(base / "cursors" / first)], check=True)
            for a in aliases:
                link = base / "cursors" / a
                if not link.exists():
                    link.symlink_to(first)
    (base / "index.theme").write_text("[Icon Theme]\nName=XP Luna Cursors\nComment=Windows XP default cursors\n")


# ---------------------------------------------------------------- sounds (freedesktop sound theme)
SOUNDS = {
    "desktop-login": "xpstart", "desktop-logout": "xpshutdn", "service-login": "xplogon", "service-logout": "xplogoff",
    "dialog-error": "xperror", "dialog-warning": "xpexcl", "dialog-information": "xpding", "dialog-question": "xpding",
    "bell": "xpding", "bell-window-system": "xpding", "audio-volume-change": "xpding",
    "message-new-instant": "xpnotify", "message": "xpnotify", "message-new-email": "xpnotify",
    "device-added": "xphdinst", "device-removed": "xphdrem", "device-added-media": "xphdinst",
    "device-removed-media": "xphdrem", "power-plug": "xphdinst", "power-unplug": "xphdrem",
    "battery-low": "xpbatlow", "battery-caution": "xpbatcrt", "trash-empty": "xprecycl",
    "window-minimized": "xpmin", "window-unminimized": "xprestor", "window-maximized": "xprestor",
    "complete": "tada", "outcome-success": "tada", "dialog-warning-auth": "xpexcl", "suspend-error": "xpcrtstp",
    "phone-incoming-call": "xpringin", "phone-outgoing-calling": "xprngout", "network-connectivity-lost": "xpcrtstp",
    "printing-error": "xperror",
}


def sounds(outdir: Path):
    import shutil
    st = outdir / "stereo"
    st.mkdir(parents=True, exist_ok=True)
    for name, wav in SOUNDS.items():
        shutil.copy(FONTS / f"{wav}.wav", st / f"{name}.wav")
    (outdir / "index.theme").write_text(
        "[Sound Theme]\nName=XP Luna\nComment=Windows XP sounds\nDirectories=stereo\n\n"
        "[stereo]\nOutputProfile=stereo\n")


def fonts(outdir: Path):
    import shutil
    outdir.mkdir(parents=True, exist_ok=True)
    for f in ("tahoma", "tahomabd", "trebuc", "trebucbd", "trebucit", "trebucbi", "framd", "framdit"):
        shutil.copy(FONTS / f"{f}.ttf", outdir / f"{f}.ttf")


def wallpaper(outdir: Path):
    import shutil
    img = outdir / "contents/images"
    img.mkdir(parents=True, exist_ok=True)
    shutil.copy(FONTS / "bliss.jpg", img / "800x600.jpg")
    (outdir / "metadata.json").write_text(
        '{\n  "KPlugin": {\n    "Id": "XPBliss",\n    "Name": "Bliss",\n    "Authors": [{"Name": "Charles O\'Rear"}],\n'
        '    "License": "personal use"\n  }\n}\n')


# ---------------------------------------------------------------- icon theme
ICO = EX / "ico"
# freedesktop / KDE names -> (module, resource id)
ICONS = {
    ("shell32", 1): "unknown application-octet-stream",
    ("shell32", 2): "x-office-document application-rtf application-msword application-vnd.oasis.opendocument.text",
    ("shell32", 3): "application-x-executable application-x-ms-dos-executable application-x-generic "
                    "application-x-desktop window applications-other",
    ("shell32", 4): "folder inode-directory folder-blue folder-yellow folder-templates folder-download folder-downloads "
                    "folder-publicshare folder-public folder-development folder-text folder-script folder-temp",
    ("shell32", 5): "folder-open document-open folder-drag-accept",
    ("shell32", 7): "media-floppy drive-removable-media-floppy",
    ("shell32", 8): "drive-removable-media drive-removable-media-usb media-removable drive-removable-media-usb-pendrive",
    ("shell32", 9): "drive-harddisk drive-harddisk-system drive-harddisk-root drive-partition drive-harddisk-solidstate "
                    "drive-harddisk-usb",
    ("shell32", 10): "folder-remote drive-remote drive-harddisk-network network-server folder-remote-symbolic",
    ("shell32", 12): "drive-optical media-optical media-optical-cd media-optical-dvd media-optical-data",
    ("shell32", 16): "computer computer-laptop user-computer",
    ("shell32", 17): "printer printer-network",
    ("shell32", 18): "folder-network network-workgroup applications-internet-network",
    ("shell32", 19): "network-server-database",
    ("shell32", 20): "applications-utilities applications-accessories",
    ("shell32", 21): "document-open-recent",
    ("shell32", 23): "system-search edit-find search",
    ("shell32", 24): "help-contents help-browser system-help help-about khelpcenter org.kde.khelpcenter",
    ("shell32", 25): "system-run krunner",
    ("shell32", 28): "system-shutdown application-exit",
    ("shell32", 32): "user-trash trash-empty",
    ("shell32", 33): "user-trash-full trash-full",
    ("shell32", 35): "user-desktop desktop",
    ("shell32", 41): "media-optical-audio",
    ("shell32", 44): "bookmarks starred emblem-favorite folder-favorites bookmark-new",
    ("shell32", 45): "dialog-password system-log-out password-manager",
    ("shell32", 47): "start-here start-here-kde start-here-kde-plasma distributor-logo kde",
    ("shell32", 48): "system-lock-screen",
    ("shell32", 137): "preferences-system systemsettings org.kde.systemsettings preferences-other applications-system",
    ("shell32", 152): "text-x-generic text-plain text-x-readme text-x-log",
    ("shell32", 154): "text-x-script application-x-shellscript text-x-python applications-development",
    ("shell32", 155): "font-x-generic application-x-font-ttf application-x-font-otf",
    ("shell32", 180): "video-display preferences-desktop-display",
    ("shell32", 220): "system-users user-identity preferences-system-users",
    ("shell32", 224): "video-x-generic video-mp4 video-x-matroska video-webm",
    ("shell32", 225): "audio-x-generic audio-mpeg audio-x-wav audio-flac audio-ogg",
    ("shell32", 226): "image-x-generic image-png image-jpeg image-gif image-webp image-svg+xml",
    ("shell32", 237): "folder-music",
    ("shell32", 238): "folder-pictures folder-image",
    ("shell32", 239): "preferences-desktop-color",
    ("shell32", 240): "edit-delete",
    ("shell32", 248): "camera-photo",
    ("shell32", 251): "text-html application-xhtml+xml",
    ("shell32", 259): "user-home go-home folder-home",
    ("shell32", 268): "preferences-desktop-accessibility",
    ("shell32", 270): "preferences-desktop-theme preferences-desktop-wallpaper preferences-desktop",
    ("shell32", 277): "preferences-desktop-sound audio-card",
    ("shell32", 283): "input-keyboard preferences-desktop-keyboard",
    ("shell32", 306): "media-flash media-flash-sd-mmc",
    ("shell32", 310): "phone",
    ("shell32", 314): "pda",
    ("shell32", 315): "scanner",
    ("shell32", 317): "camera-video camera-web",
    ("shell32", 331): "media-eject",
    ("shell32", 339): "preferences-system-time",
    ("shell32", 512): "internet-web-browser web-browser applications-internet",
    ("mydocs", 100): "folder-documents user-documents",
    ("notepad", 2): "accessories-text-editor org.kde.kate kate org.kde.kwrite kwrite text-editor",
    ("calc", "SC"): "accessories-calculator org.kde.kcalc kcalc gnome-calculator",
    ("cmd", "IDI_APPICON"): "utilities-terminal org.kde.konsole konsole terminal",
    ("taskmgr", 107): "utilities-system-monitor org.kde.plasma-systemmonitor ksysguard system-monitor",
    ("mspaint", 2): "applications-graphics kolourpaint org.kde.kolourpaint",
    ("sol", 500): "applications-games kpat org.kde.kpat",
    ("winmine", 100): "kmines org.kde.kmines",
    ("timedate", 200): "preferences-system-date-time clock",
    ("sysdm", 1): "kinfocenter org.kde.kinfocenter hwinfo",
    ("explorer", 100): "system-file-manager org.kde.dolphin dolphin file-manager",
    ("explorer", 109): "dialog-information",
    ("explorer", 110): "dialog-warning",
    ("explorer", 111): "dialog-error",
    ("explorer", 254): "internet-mail mail-client",
    ("appwiz", 1500): "system-software-install plasmadiscover org.kde.discover applications-system-install",
    ("main", 100): "input-mouse preferences-desktop-mouse",
    ("powercfg", 200): "preferences-system-power",
    ("mmsys", 4363): "audio-volume-high audio-volume-medium audio-volume-low audio-speakers",
    ("mmsys", 4385): "audio-volume-muted",
    ("mmsys", 4365): "applications-multimedia",
    ("xpsp2res", 2020): "view-refresh",
}
MODFILE = {"shell32": "shell32.dll", "mydocs": "mydocs.dll", "notepad": "notepad.exe", "calc": "calc.exe",
           "cmd": "cmd.exe", "taskmgr": "taskmgr.exe", "mspaint": "mspaint.exe", "sol": "sol.exe",
           "winmine": "winmine.exe", "timedate": "timedate.cpl", "sysdm": "sysdm.cpl", "explorer": "explorer.exe",
           "appwiz": "appwiz.cpl", "main": "main.cpl", "powercfg": "powercfg.cpl", "mmsys": "mmsys.cpl",
           "xpsp2res": "xpsp2res.dll"}
SIZES = [16, 22, 24, 32, 48, 64, 96, 128, 256]


def ico_images(path):
    """Best (32-bit) image for each native size of an .ico."""
    im = Image.open(path)
    out = {}
    for s in im.ico.sizes():
        try:
            out[s[0]] = im.ico.getimage(s, bpp=32).convert("RGBA")
        except Exception:
            out[s[0]] = im.ico.getimage(s).convert("RGBA")
    return out


def render_size(imgs, size):
    if size in imgs:
        return imgs[size]
    bigger = [s for s in imgs if s > size]
    src = imgs[min(bigger)] if bigger else imgs[max(imgs)]
    return src.resize((size, size), Image.LANCZOS)


def icons(outdir: Path):
    for (mod, rid), names in ICONS.items():
        f = ICO / MODFILE[mod] / f"{MODFILE[mod]}_14_{rid}.ico"
        if not f.exists():
            print("missing icon", f.name)
            continue
        imgs = ico_images(f)
        for size in SIZES:
            d = outdir / f"{size}x{size}"
            d.mkdir(parents=True, exist_ok=True)
            first, *rest = names.split()
            render_size(imgs, size).save(d / f"{first}.png")
            for n in rest:
                link = d / f"{n}.png"
                if not link.exists():
                    link.symlink_to(f"{first}.png")
    dirs = ",".join(f"{s}x{s}" for s in SIZES)
    body = "".join(f"\n[{s}x{s}]\nSize={s}\nType=Fixed\nContext=Applications\n" for s in SIZES)
    (outdir / "index.theme").write_text(
        f"[Icon Theme]\nName=XP Luna Icons\nComment=Windows XP icons\nInherits=breeze,hicolor\n"
        f"Directories={dirs}\n{body}")


# ---------------------------------------------------------------- Plasma taskbar
def tile_v(im, height, top, bottom):
    """Grow im vertically by tiling the rows between top and bottom margins."""
    w, h = im.size
    mid = im.crop((0, top, w, h - bottom))
    out = Image.new("RGBA", (w, height))
    out.alpha_composite(im.crop((0, 0, w, top)), (0, 0))
    y = top
    while y < height - bottom:
        out.alpha_composite(mid, (0, y))
        y += mid.size[1]
    out.alpha_composite(im.crop((0, h - bottom, w, h)), (0, height - bottom))
    return out


def hints_svg(prefix, x, y, top, bottom, left, right):
    p = f"{prefix}-" if prefix else ""
    return (f'<rect id="{p}hint-top-margin" x="{x}" y="{y}" width="1" height="{top}" fill="none"/>'
            f'<rect id="{p}hint-bottom-margin" x="{x+2}" y="{y}" width="1" height="{bottom}" fill="none"/>'
            f'<rect id="{p}hint-left-margin" x="{x+4}" y="{y}" width="{left}" height="1" fill="none"/>'
            f'<rect id="{p}hint-right-margin" x="{x+4}" y="{y+2}" width="{right}" height="1" fill="none"/>')


def slice9(prefix, im, margins, ox, oy):
    """Emit 9 <image> elements for a frame using margins (l, r, t, b)."""
    l, r, t, b = margins
    w, h = im.size
    cols = [(0, l, "left"), (l, w - r, ""), (w - r, w, "right")]
    rows = [(0, t, "top"), (t, h - b, ""), (h - b, h, "bottom")]
    out = []
    for y0, y1, rn in rows:
        for x0, x1, cn in cols:
            name = (rn + cn) or "center"
            eid = f"{prefix}-{name}" if prefix else name
            out.append(image_el(eid, im.crop((x0, y0, x1, y1)), ox + x0, oy + y0))
    return out


def plasma_taskbar(theme_dir: Path, panel_h=30, tray_w=0, screen_w=1920):
    """Panels disable their edge borders at screen edges, so the tray area is baked into
    the centre image, which Plasma stretches across the panel (1:1 when widths match)."""
    tile = tile_v(part("TASKBARBACKGROUND"), panel_h, 15, 11)
    W = screen_w if tray_w else tile.size[0]
    bg = Image.new("RGBA", (W, panel_h))
    for x in range(0, W, tile.size[0]):
        bg.alpha_composite(tile, (x, 0))
    if tray_w:
        # [TrayNotifyHoriz::TrayNotify.Background] SizingMargins 34,10,12,12
        tray = part("TASKBARTRAY")
        px = tray.load()
        for y in range(tray.size[1]):            # TransparentColor = 255 0 0
            for x in range(tray.size[0]):
                if px[x, y][:3] == (255, 0, 0):
                    px[x, y] = (0, 0, 0, 0)
        bg.alpha_composite(nine(tray, (tray_w, panel_h), (34, 10, 12, 12)), (W - tray_w, 0))
    els = [image_el("center", bg, 0, 0), hints_svg("", W + 10, 0, 0, 0, 0, 0)]
    (theme_dir / "widgets/panel-background.svg").write_text(svg_doc("\n".join(els), W + 20, panel_h))

    btn = frames(part("TASKBANDBUTTON"), 6)
    flash = part("TASKBANDFLASHBUTTON")
    states = {"normal": btn[0], "minimized": btn[0], "hover": btn[1], "focus": btn[4], "attention": flash}
    els, x = [], 0
    for pre, im in states.items():
        im = tile_v(im, panel_h, 15, 8)
        els += slice9(pre, im, (17, 5, 15, 8), x, 0)
        els.append(hints_svg(pre, x, panel_h + 4, 6, 5, 8, 6))
        x += 40
    (theme_dir / "widgets/tasks.svg").write_text(svg_doc("\n".join(els), x, panel_h + 12))


# ---------------------------------------------------------------- Welcome screen pieces (logonui.exe)
WELCOME = {100: "glow", 123: "xplogo", 124: "divider", 125: "topline", 126: "bottomline", 112: "usersel",
           113: "userframe", 119: "userframe-sel", 114: "chess", 102: "password", 103: "go", 104: "go-hot",
           107: "turnoff", 121: "turnoff-hot", 105: "help", 106: "help-hot"}


def welcome_images(outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    for rid, name in WELCOME.items():
        load_bmp(EX / "logonui" / f"logonui.exe_2_{rid}.bmp").save(outdir / f"{name}.png")


# ---------------------------------------------------------------- XP Start menu widget assets
def start_menu_assets(outdir: Path):
    """Compose the Start panel pieces at XP's default pane sizes ([StartPanel.*] in the theme INI)."""
    outdir.mkdir(parents=True, exist_ok=True)
    for st in range(3):
        start_button(outdir / f"start-{st}-en.png", st, text="start")
        start_button(outdir / f"start-{st}-pt.png", st, text="iniciar")
    # XP "Turn off computer" dialog (msgina.dll): background, flag, 3 buttons x (normal, pressed, hot)
    msg = EX / "msgina"
    try:
        load_bmp(msg / "msgina.dll_2_20142.bmp").save(outdir / "turnoff-bg.png")
        load_bmp(msg / "msgina.dll_2_20141.bmp").save(outdir / "turnoff-flag.png")
        strip = frames(load_bmp(msg / "msgina.dll_2_20150.bmp"), 10)
        for i, name in enumerate(("off", "standby", "restart")):
            for st in range(3):
                strip[i * 3 + st].save(outdir / f"to-{name}-{st}.png")
    except FileNotFoundError:
        print("warning: Turn-off dialog images not on this disc", file=__import__("sys").stderr)
    btn = frames(part("BUTTON"), 5)
    for st, i in enumerate((0, 1, 2)):          # normal, hot, pressed
        nine(btn[i], (66, 21), (3, 3, 3, 3)).save(outdir / f"cancel-{st}.png")
    nine(part("STARTUSERPANEL"), (380, 64), (59, 60, 62, 0)).save(outdir / "userpane.png")
    nine(part("STARTPANELMFUBACKGROUND"), (190, 336), (2, 153, 3, 0)).save(outdir / "left.png")
    nine(part("STARTPANELPLACESBACKGROUND"), (190, 336), (172, 7, 3, 1)).save(outdir / "right.png")
    nine(part("STARTPANELMOREPROGBACKGROUND"), (190, 30), (3, 0, 0, 1)).save(outdir / "moreprog.png")
    nine(part("STARTPANELLOGOFFBACKGROUND"), (380, 40), (49, 47, 0, 38)).save(outdir / "logoff.png")
    part("USERTILEBACKGROUND").save(outdir / "usertile.png")
    part("STARTPROGRAMSSEPARATOR").save(outdir / "sep-prog.png")
    part("STARTPLACESSEPARATOR").save(outdir / "sep-places.png")
    part("STARTPANELMOREPROGARROW").save(outdir / "arrow.png")
    part("STARTPANELMOREPROGARROWHOT").save(outdir / "arrow-hot.png")
    for suffix, name in (("", "STARTPANELLOGOFFBUTTONS"), ("-hot", "STARTPANELLOGOFFBUTTONSHOT")):
        im = part(name)
        im.crop((24, 0, 48, 24)).save(outdir / f"logoff-key{suffix}.png")
        im.crop((48, 0, 72, 24)).save(outdir / f"turnoff{suffix}.png")
