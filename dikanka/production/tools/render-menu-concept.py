"""Export the SVG design via Inkscape, with the same local fonts.

Requires fonttools, brotli and Inkscape. Converted preview fonts are temporary.
"""
import os
from pathlib import Path
import subprocess
import tempfile
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
with tempfile.TemporaryDirectory(prefix="dikanka-design-fonts-") as temp:
    directory = Path(temp)
    for family, source in [
        ("MenuScript", "ogon-9f3c71a4/fonts/marck-script-cyrillic-400-normal.woff2"),
        ("MenuSans", "sov-50418a1c/fonts/cdf0a3bd8c.woff2"),
        ("MenuSansLatin", "sov-50418a1c/fonts/35841fe72f.woff2"),
    ]:
        font = TTFont(REPO / source)
        for name in font["name"].names:
            if name.nameID in (1, 4, 6, 16):
                name.string = family.encode(name.getEncoding())
            elif name.nameID in (2, 17):
                name.string = "Regular".encode(name.getEncoding())
        font.flavor = None
        font.save(directory / (family + ".ttf"))
    config = directory / "fonts.conf"
    config.write_text(
        '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">'
        '<fontconfig><include ignore_missing="yes">/etc/fonts/fonts.conf</include>'
        f"<dir>{directory}</dir></fontconfig>"
    )
    env = dict(os.environ, FONTCONFIG_FILE=str(config))
    result = subprocess.run([
        "inkscape", str(ROOT / "concepts/menu-v06.svg"), "--export-type=png",
        "--export-filename=" + str(ROOT / "concepts/menu-v06.png"),
        "--export-width=1920", "--export-height=1080",
    ], env=env, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError("Inkscape export failed; code " + str(result.returncode))
    print(ROOT / "concepts/menu-v06.png")
