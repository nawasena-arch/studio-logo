"""Chromium untuk merender PNG dan PDF."""
import base64
import re
from contextlib import contextmanager

from playwright.sync_api import Error, sync_playwright

from .data import FONT, Galat


@contextmanager
def buka():
    with sync_playwright() as p:
        b = None
        for saluran in (None, "chrome", "msedge"):
            try:
                b = p.chromium.launch(channel=saluran)
                break
            except Error:
                continue
        if b is None:
            raise Galat("Peramban belum ada. Jalankan: python -m playwright install chromium")
        try:
            yield b.new_page()
        finally:
            b.close()


def potret(pg, svg, lebar, tinggi, latar=None):
    """PNG satu SVG, seukuran persis; tembus pandang bila latar kosong."""
    pg.set_viewport_size({"width": lebar, "height": tinggi})
    pg.set_content(f"<style>body{{margin:0;background:{latar or 'transparent'}}}"
                   f"svg{{display:block;width:100vw;height:100vh}}</style>{svg}")
    return pg.screenshot(omit_background=latar is None)


def gaya_font():
    """@font-face dari font yang ikut di repo, sehingga hasil sama di semua komputer."""
    o = ""
    for berat, f in ((400, "Regular"), (700, "Bold"), (800, "ExtraBold")):
        isi = base64.b64encode((FONT / f"EncodeSansSemiExpanded-{f}.ttf").read_bytes()).decode()
        o += f"@font-face{{font-family:S;font-weight:{berat};src:url(data:font/ttf;base64,{isi})}}"
    return o


def tanpa_ukuran(svg):
    """SVG untuk disisipkan ke HTML: ukurannya mengikuti wadah."""
    svg = re.sub(r"<title>.*?</title>\n?", "", svg)
    return re.sub(r' width="[^"]*" height="[^"]*" role="img"', "", svg, count=1)
