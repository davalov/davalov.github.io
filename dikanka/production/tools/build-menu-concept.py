"""Build a static design sheet, with untouched film photographs and vector type.

This is a preproduction drawing, not game or fullscreen implementation.
"""
import base64
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]


def data_url(path, media):
    return "data:" + media + ";base64," + base64.b64encode(path.read_bytes()).decode()


def font_face(family, path, unicode_range):
    url = data_url(path, "font/woff2")
    return (
        "@font-face{font-family:" + family + ";src:url(" + url
        + ") format('woff2');font-weight:500;unicode-range:" + unicode_range + ";}"
    )


fonts = (
    font_face("MenuScript", REPO / "ogon-9f3c71a4/fonts/marck-script-cyrillic-400-normal.woff2",
              "U+0301,U+0400-052F,U+2116")
    + font_face("MenuScript", REPO / "ogon-9f3c71a4/fonts/marck-script-latin-400-normal.woff2",
                "U+0000-00FF,U+2000-206F")
    + font_face("MenuSans", REPO / "sov-50418a1c/fonts/cdf0a3bd8c.woff2",
                "U+0301,U+0400-052F,U+2116")
    + font_face("MenuSansLatin", REPO / "sov-50418a1c/fonts/35841fe72f.woff2",
                "U+0000-00FF,U+2000-206F")
)

bg = data_url(ROOT / "concepts/menu-v06-background.png", "image/png")
parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">',
    "<title>Вечера на хуторе близ Диканьки — концепт гостевого меню, версия 06</title>",
    "<desc>Статический макет. Месяца и служебной панели нет. Четыре фотографических портрета из фильма; финал справа внизу.</desc>",
    "<defs><style>" + fonts + """
    .title{font-family:MenuScript,serif;font-size:108px;fill:#fff6e2;font-weight:500}
    .label{font-family:MenuSans,sans-serif;font-size:36px;fill:#fff9ed;font-weight:500}
    .number{font-family:MenuSansLatin,MenuSans,sans-serif;font-size:31px;fill:#e9d4a9}
    .small{font-family:MenuSans,sans-serif;font-size:25px;fill:#f4ead5}
    </style>
    <linearGradient id="topShade" x2="0" y2="1">
      <stop stop-color="#03111f" stop-opacity=".85"/>
      <stop offset=".31" stop-color="#03111f" stop-opacity=".34"/>
      <stop offset=".68" stop-color="#03111f" stop-opacity=".05"/>
      <stop offset="1" stop-color="#03111f" stop-opacity=".42"/>
    </linearGradient>
    <filter id="textShadow" x="-25%" y="-30%" width="150%" height="170%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="3" result="blur"/>
      <feOffset in="blur" dx="0" dy="2" result="offset"/>
      <feFlood flood-color="#020b13" flood-opacity=".95" result="color"/>
      <feComposite in="color" in2="offset" operator="in" result="shadow"/>
      <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="frameShadow" x="-25%" y="-25%" width="150%" height="160%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="10" result="blur"/>
      <feOffset in="blur" dx="0" dy="7" result="offset"/>
      <feFlood flood-color="#020a14" flood-opacity=".65" result="color"/>
      <feComposite in="color" in2="offset" operator="in" result="shadow"/>
      <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    </defs>""",
    '<image x="0" y="0" width="1920" height="1080" preserveAspectRatio="xMidYMid slice" href="' + bg + '"/>',
    '<rect width="1920" height="1080" fill="url(#topShade)"/>',
    '<g text-anchor="middle" filter="url(#textShadow)">'
    '<text class="title" x="960" y="111">Вечера на хуторе</text>'
    '<text class="title" x="960" y="215">близ Диканьки</text></g>',
]
portraits = [
    dict(id="oksana", path="oksana-540.jpg", time=540, x=105, y=442, w=355, h=350,
         crop=(75, 35, 665, 655), num=1, tx=150, ty=349, lines=["Рождественские", "гадания"]),
    dict(id="vakula", path="vakula-3280.jpg", time=3280, x=598, y=655, w=330, h=305,
         crop=(530, 0, 715, 720), num=3, tx=641, ty=567, lines=["Черевички", "для Оксаны"]),
    dict(id="devil", path="devil-3288.jpg", time=3288, x=1095, y=373, w=330, h=300,
         crop=(210, 0, 850, 720), num=4, tx=1139, ty=287, lines=["Полёт", "в Петербург"]),
    dict(id="solokha", path="solokha-2532.jpg", time=2532, x=1460, y=509, w=340, h=350,
         crop=(335, 0, 700, 720), num=2, tx=1504, ty=422, lines=["Мешки", "Солохи"]),
]
provenance = []
for p in portraits:
    key = p["id"]
    x, y, w, h = (p[k] for k in ("x", "y", "w", "h"))
    path = ROOT / "frames-hd" / p["path"]
    original = path.read_bytes()
    photo = data_url(path, "image/jpeg")
    # Portraits are SVG image viewports; their source JPEG bytes stay untouched.
    arch = (
        f"M{x},{y+h} V{y+92} Q{x},{y} {x+w/2},{y} "
        f"Q{x+w},{y} {x+w},{y+92} V{y+h} Z"
    )
    cx, cy, cw, ch = p["crop"]
    parts.append(f'<defs><clipPath id="clip-{key}"><path d="{arch}"/></clipPath></defs>')
    parts.append(f'<path d="{arch}" fill="#07101b" filter="url(#frameShadow)"/>')
    parts.append(
        f'<g clip-path="url(#clip-{key})"><svg x="{x}" y="{y}" width="{w}" height="{h}" '
        f'viewBox="{cx} {cy} {cw} {ch}" preserveAspectRatio="xMidYMid slice">'
        f'<image width="1280" height="720" href="{photo}"/></svg></g>'
    )
    parts.append(f'<path d="{arch}" fill="none" stroke="#dac49b" stroke-opacity=".85" stroke-width="1.5"/>')
    tx, ty = p["tx"], p["ty"]
    parts.append(
        f'<g filter="url(#textShadow)"><circle cx="{tx-31}" cy="{ty-12}" r="22" '
        f'fill="#071321" fill-opacity=".72" stroke="#dbc291" stroke-width="1.4"/>'
        f'<text class="number" x="{tx-31}" y="{ty-2}" text-anchor="middle">{p["num"]}</text>'
    )
    for i, line in enumerate(p["lines"]):
        parts.append(f'<text class="label" x="{tx+7}" y="{ty+43*i}">{line}</text>')
    parts.append("</g>")
    provenance.append(dict(
        character=key, path="frames-hd/" + p["path"], source_time_seconds=p["time"],
        sha256=hashlib.sha256(original).hexdigest(),
        image_bytes_unchanged_in_svg=True, viewport=list(p["crop"]),
    ))

parts.append("""
<g filter="url(#textShadow)">
  <circle cx="1424" cy="974" r="24" fill="#071321" fill-opacity=".76"
          stroke="#dbc291" stroke-width="1.4"/>
  <text class="number" x="1424" y="985" text-anchor="middle">5</text>
  <text class="label" x="1466" y="985">Финал</text>
  <text class="small" x="1466" y="1024">Чудеса рождественской ночи</text>
</g>
</svg>""")
target = ROOT / "concepts/menu-v06.svg"
target.write_text("".join(parts), encoding="utf-8")
(ROOT / "concepts/menu-v06-provenance.json").write_text(json.dumps({
    "type": "static_design_concept",
    "size_pixels": [1920, 1080],
    "approval": "pending",
    "source_url": "https://rutube.ru/video/7b00fb9f31627a3d8f22c16874d044e0/",
    "source_stream_size_pixels": [1280, 720],
    "original_hd_or_no_prior_processing": "not_confirmed",
    "background": {
        "path": "menu-v06-background.png",
        "reference": "frames-hd/courtyard-1464.jpg",
        "processing": "image generation cleanup of people; no portraits in generated plate",
    },
    "portraits": provenance,
    "text": "embedded-font SVG text, not image-generated lettering",
    "moon_visible": False,
    "guest_service_controls_visible": False,
    "final_location": "lower_right",
    "game_implemented": False,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(target)
