"""Membuat semua varian dan ikon dari SVG master."""
import io
import json
import re
from html import escape

from PIL import Image

from . import bentuk
from .data import SUSUNAN, VARIAN
from .peramban import buka, potret


def rencana(logo):
    """({jalur: teks}, {jalur: (svg, lebar px)}) tanpa menulis apa pun."""
    teks, png = {}, {}
    for j in (*SUSUNAN, "simbol-kecil"):
        for v in VARIAN:
            s = bentuk.buat(logo, j, v)
            teks[f"varian/svg/{v}/{j}-{v}.svg"] = s
            if j != "simbol-kecil":
                for px in ((256, 1024) if j == "simbol" else (600, 2000)):
                    png[f"varian/png/{v}/{j}-{v}-{px}px.png"] = (s, px)
    utama = logo.data.get("ikon", {}).get("latar", "gelap")
    aplikasi = bentuk.ikon(logo, 1024, utama, 0.94)
    bulat = bentuk.ikon(logo, 1024, utama, 0.94, sudut=230)
    for nama, s, px in (("aplikasi/ikon-persegi", aplikasi, 1024), ("aplikasi/ikon-sudut-bulat", bulat, 1024),
                        ("media-sosial/avatar-gelap", bentuk.ikon(logo, 1080, "gelap", 0.9), 1080),
                        ("media-sosial/avatar-terang", bentuk.ikon(logo, 1080, "terang", 0.9), 1080)):
        teks[f"ikon/{nama}.svg"] = s
        png[f"ikon/{nama}-{px}px.png"] = (s, px)
    kecil = bentuk.buat(logo, "simbol-kecil", "terang")
    teks["ikon/web/favicon.svg"] = bentuk.favicon(logo)
    png |= {f"ikon/web/favicon-{n}.png": (kecil, n) for n in (16, 32, 48)}
    png["ikon/web/apple-touch-icon.png"] = (aplikasi, 180)
    png["ikon/web/icon-192.png"] = (bulat, 192)
    png["ikon/web/icon-512.png"] = (bulat, 512)
    png["ikon/web/maskable-512.png"] = (bentuk.ikon(logo, 512, utama, 0.78), 512)
    tema = logo.hex(utama, "latar")
    teks["ikon/web/head-snippet.html"] = (
        '<link rel="icon" href="/favicon.ico" sizes="48x48">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<link rel="manifest" href="/site.webmanifest">\n'
        f'<meta name="theme-color" content="{escape(tema)}">\n')
    gambar = [("icon-192", 192, None), ("icon-512", 512, None), ("maskable-512", 512, "maskable")]
    teks["ikon/web/site.webmanifest"] = json.dumps({
        "name": logo.nama,
        "icons": [{"src": f"/{n}.png", "sizes": f"{p}x{p}", "type": "image/png", **({"purpose": t} if t else {})}
                  for n, p, t in gambar],
        "theme_color": tema, "background_color": tema, "display": "standalone"}, indent=2, ensure_ascii=False) + "\n"
    return teks, png


def tulis(logo, teks, png):
    for f, s in teks.items():
        p = logo.paket / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(s, "utf-8", newline="\n")
    with buka() as pg:
        for f, (s, px) in png.items():
            w, h = map(float, re.search(r'viewBox="0 0 (\S+) ([^"]+)"', s).groups())
            p = logo.paket / f
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(potret(pg, s, px, round(px * h / w)))
    im = [Image.open(io.BytesIO((logo.paket / f"ikon/web/favicon-{n}.png").read_bytes())).convert("RGBA") for n in (16, 32, 48)]
    im[2].save(logo.paket / "ikon/web/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=im[:2])
    return len(teks) + len(png) + 1
