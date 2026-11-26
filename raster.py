"""Turn 9-slice frames into embedded PNG slices.

Qt's SVG renderer sizes an element by its geometry and ignores clip-paths, and
<pattern> fills break when edges are stretched.  So each frame is drawn once as a
vector shape, rendered with rsvg-convert at SCALE x, and every slice is cropped
and embedded as an <image> whose box is exactly the slice rectangle.
"""
import base64, io, subprocess, tempfile
from pathlib import Path
from PIL import Image

SCALE = 3


def slices(defs: str, shapes: list, width: int, height: int):
    """shapes: list of (svg_markup, [(element_id, x, y, w, h), ...]).
    Returns a string of <image> elements."""
    body = "".join(s for s, _ in shapes)
    src = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}"><defs>{defs}</defs>{body}</svg>')
    with tempfile.TemporaryDirectory() as td:
        sp, pp = Path(td, "s.svg"), Path(td, "s.png")
        sp.write_text(src)
        subprocess.run(["rsvg-convert", "-z", str(SCALE), str(sp), "-o", str(pp)], check=True)
        img = Image.open(pp).convert("RGBA")
    out = []
    for _, parts in shapes:
        for eid, x, y, w, h in parts:
            if w <= 0 or h <= 0:
                continue
            crop = img.crop((round(x * SCALE), round(y * SCALE), round((x + w) * SCALE), round((y + h) * SCALE)))
            buf = io.BytesIO()
            crop.save(buf, "PNG", optimize=True)
            b64 = base64.b64encode(buf.getvalue()).decode()
            out.append(f'<image id="{eid}" x="{x}" y="{y}" width="{w}" height="{h}" '
                       f'preserveAspectRatio="none" xlink:href="data:image/png;base64,{b64}"/>')
    return "\n".join(out)
