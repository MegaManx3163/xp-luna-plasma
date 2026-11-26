#!/usr/bin/env python3
"""Extract the Windows XP files this theme needs from YOUR OWN Windows XP install disc image.

    python3 extract_iso.py /path/to/windows-xp.iso

Works with 32-bit (I386) and x64 (AMD64) discs. Nothing extracted here is part of this
project or may be redistributed: the files stay in ./iso-extract on your machine.

Needs: 7z (p7zip / 7zip), cabextract, wrestool (icoutils).
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "iso-extract"

# final file name -> what the file is called on the disc (compressed names end in "_")
FILES = {
    # luna.msstyles (8.3 name on x64 discs); always stored as luna.mst here
    "luna.mst": ["LUNA.MS_", "LUNA.MSSTYLES", "LUNA.MST"],
    # fonts
    "tahoma.ttf": ["TAHOMA.TT_", "TAHOMA.TTF"], "tahomabd.ttf": ["TAHOMABD.TT_", "TAHOMABD.TTF"],
    "trebuc.ttf": ["TREBUC.TT_", "TREBUC.TTF"], "trebucbd.ttf": ["TREBUCBD.TT_", "TREBUCBD.TTF"],
    "trebucit.ttf": ["TREBUCIT.TT_", "TREBUCIT.TTF"], "trebucbi.ttf": ["TREBUCBI.TT_", "TREBUCBI.TTF"],
    "framd.ttf": ["FRAMD.TT_", "FRAMD.TTF"], "framdit.ttf": ["FRAMDIT.TT_", "FRAMDIT.TTF"],
    # wallpaper
    "bliss.jpg": ["BLISS.JP_", "BLISS.JPG"],
    # programs / libraries that hold icons, cursors and bitmaps
    "shell32.dll": ["SHELL32.DL_", "SHELL32.DLL"], "explorer.exe": ["EXPLORER.EX_", "EXPLORER.EXE"],
    "msgina.dll": ["MSGINA.DL_", "MSGINA.DLL"], "logonui.exe": ["LOGONUI.EX_", "LOGONUI.EXE"],
    "user32.dll": ["USER32.DL_", "USER32.DLL"], "mydocs.dll": ["MYDOCS.DL_", "MYDOCS.DLL"],
    "notepad.exe": ["NOTEPAD.EX_", "NOTEPAD.EXE"], "calc.exe": ["CALC.EX_", "CALC.EXE"],
    "cmd.exe": ["CMD.EX_", "CMD.EXE"], "taskmgr.exe": ["TASKMGR.EX_", "TASKMGR.EXE"],
    "mspaint.exe": ["MSPAINT.EX_", "MSPAINT.EXE"], "sol.exe": ["SOL.EX_", "SOL.EXE"],
    "winmine.exe": ["WINMINE.EX_", "WINMINE.EXE"], "timedate.cpl": ["TIMEDATE.CP_", "TIMEDATE.CPL"],
    "sysdm.cpl": ["SYSDM.CP_", "SYSDM.CPL"], "appwiz.cpl": ["APPWIZ.CP_", "APPWIZ.CPL"],
    "main.cpl": ["MAIN.CP_", "MAIN.CPL"], "powercfg.cpl": ["POWERCFG.CP_", "POWERCFG.CPL"],
    "mmsys.cpl": ["MMSYS.CP_", "MMSYS.CPL"], "xpsp2res.dll": ["XPSP2RES.DL_", "XPSP2RES.DLL"],
}
SOUNDS = ["xpstart", "xpshutdn", "xplogon", "xplogoff", "xperror", "xpexcl", "xpding", "xpnotify",
          "xphdinst", "xphdrem", "xpbatlow", "xpbatcrt", "xprecycl", "xpmin", "xprestor", "tada",
          "xpcrtstp", "xpringin", "xprngout"]
for s in SOUNDS:
    FILES[f"{s}.wav"] = [f"{s.upper()}.WA_", f"{s.upper()}.WAV"]

REQUIRED = {"luna.mst", "explorer.exe", "framdit.ttf"}          # theme cannot be built without these
ICON_FILES = ["shell32.dll", "mydocs.dll", "notepad.exe", "calc.exe", "cmd.exe", "taskmgr.exe", "mspaint.exe",
              "sol.exe", "winmine.exe", "timedate.cpl", "sysdm.cpl", "explorer.exe", "appwiz.cpl", "main.cpl",
              "powercfg.cpl", "mmsys.cpl", "xpsp2res.dll"]


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def tool(*names):
    for n in names:
        if shutil.which(n):
            return n
    sys.exit(f"missing tool: {' or '.join(names)} (see README, Requirements)")


def iso_listing(sevenz, iso):
    out = run([sevenz, "l", "-slt", "-ba", str(iso)]).stdout.decode(errors="ignore")
    return [m.group(1).replace("\\", "/") for m in re.finditer(r"^Path = (.+)$", out, re.M)]


def unpack_one(src: Path, dest: Path, name: str):
    """Decompress a CAB-compressed file (NAME.EX_) or copy a plain one to dest/name."""
    if src.name.endswith("_"):
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["cabextract", "-q", "-d", td, str(src)], capture_output=True)
            got = [p for p in Path(td).rglob("*") if p.is_file()]
            if not got:
                return False
            shutil.move(str(got[0]), dest / name)
    else:
        shutil.copy(src, dest / name)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("iso", type=Path, help="Windows XP installation disc image (.iso)")
    ap.add_argument("--out", type=Path, default=OUT, help="where to put the extracted files (default: ./iso-extract)")
    args = ap.parse_args()
    if not args.iso.is_file():
        sys.exit(f"not a file: {args.iso}")
    sevenz = tool("7z", "7zz", "7za")
    tool("cabextract")
    tool("wrestool")

    out = args.out
    x = out / "x"
    if out.exists():
        shutil.rmtree(out)
    x.mkdir(parents=True)

    print(f"Reading {args.iso.name} ...")
    paths = iso_listing(sevenz, args.iso)
    sysdirs = {p.split("/")[0] for p in paths if re.match(r"^(i386|amd64)/", p, re.I)}
    if not sysdirs:
        sys.exit("this does not look like a Windows XP install disc (no I386 or AMD64 folder)")
    # prefer AMD64 on x64 discs (they also carry an I386 folder for 32-bit programs)
    sysdir = sorted(sysdirs, key=lambda d: d.upper() != "AMD64")[0]
    print(f"System folder: {sysdir}")
    by_name = {}
    for p in paths:
        parts = p.split("/")
        if len(parts) == 2 and parts[0] == sysdir:
            by_name[parts[1].upper()] = p

    wanted = {}
    for final, cands in FILES.items():
        for c in cands:
            if c in by_name:
                wanted[final] = by_name[c]
                break

    with tempfile.TemporaryDirectory() as td:
        raw = Path(td)
        # 1) individual (compressed) files
        if wanted:
            run([sevenz, "e", "-y", f"-o{raw}", str(args.iso)] + sorted(set(wanted.values())))
        for final, isopath in wanted.items():
            unpack_one(raw / Path(isopath).name, x, final)

        # 2) anything still missing may sit inside the disc's .CAB archives (service-pack media)
        missing = [f for f in FILES if not (x / f).exists()]
        cabs = [p for p in paths if p.split("/")[0] == sysdir and p.upper().endswith(".CAB")]
        if missing and cabs:
            run([sevenz, "e", "-y", f"-o{raw / 'cabs'}", str(args.iso)] + cabs)
            for cab in sorted((raw / "cabs").glob("*")):
                listing = subprocess.run(["cabextract", "-l", str(cab)], capture_output=True).stdout.decode(errors="ignore")
                inside = {ln.split("|")[-1].strip().upper(): ln.split("|")[-1].strip()
                          for ln in listing.splitlines() if "|" in ln}
                for final in list(missing):
                    for c in FILES[final]:
                        if c in inside:
                            subprocess.run(["cabextract", "-q", "-F", inside[c], "-d", str(raw / "fromcab"), str(cab)],
                                           capture_output=True)
                            src = raw / "fromcab" / inside[c]
                            if src.exists() and unpack_one(src, x, final):
                                missing.remove(final)
                            break

    missing = [f for f in FILES if not (x / f).exists()]
    lost_required = REQUIRED & set(missing)
    if lost_required:
        sys.exit(f"could not find {', '.join(sorted(lost_required))} on this disc")
    if missing:
        print(f"Not on this disc (the theme will skip them): {', '.join(sorted(missing))}")

    # 3) resources: Luna bitmaps + metrics, Welcome / Turn-off screens, cursors, icons
    print("Extracting resources ...")
    def wres(args_, dest):
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(["wrestool", "-x"] + args_ + ["-o", str(dest)], capture_output=True)

    wres([str(x / "luna.mst")], out / "luna")
    wres(["--raw", "--type=TEXTFILE", str(x / "luna.mst")], out / "luna-text")
    for ini in (out / "luna-text").glob("*_INI"):
        m = re.search(r"NORMAL(BLUE|HOMESTEAD|METALLIC)_INI$", ini.name)
        if m:
            text = ini.read_bytes().decode("utf-16-le", errors="ignore").replace("\r", "").lstrip("﻿")
            (out / f"normal{m.group(1).lower()}.ini").write_text(text)
    for exe, folder in (("explorer.exe", "explorer"), ("logonui.exe", "logonui"), ("msgina.dll", "msgina")):
        if (x / exe).exists():
            wres(["--type=2", str(x / exe)], out / folder)
    if (x / "user32.dll").exists():
        wres(["--type=12", str(x / "user32.dll")], out / "u32cur")
    for f in ICON_FILES:
        if (x / f).exists():
            wres(["--type=14", str(x / f)], out / "ico" / f)

    if not (out / "luna" / "luna.mst_2_BLUE_STARTBUTTON_BMP.bmp").exists():
        sys.exit("luna.msstyles was found but its images could not be read (is icoutils installed?)")
    print(f"Done. Extracted files are in {out} (for your own use only).")


if __name__ == "__main__":
    main()
