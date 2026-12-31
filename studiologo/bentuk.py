"""Geometri dan penyusunan SVG. Hasilnya koordinat akhir, tanpa transform dan tanpa font."""
from html import escape

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

TEPI = 24      # tepi kosong berkas logo
TINGGI = 320   # tinggi simbol pada susunan mendatar


def angka(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def ubah(d, s, dx, dy):
    pena = SVGPathPen(None, ntos=angka)
    parse_path(d, TransformPen(pena, (s, 0, 0, s, dx, dy)))
    return pena.getCommands()


def batas(jalur):
    """(x0, y0, x1, y1) yang membungkus semua jalur."""
    pena = BoundsPen(None)
    for _, d, _ in jalur:
        parse_path(d, pena)
    return pena.bounds


def taruh(jalur, s, dx, dy):
    return [(p, ubah(d, s, dx, dy), r) for p, d, r in jalur]


def gambar(jalur, warna):
    """Jalur menjadi elemen <path>. `warna` = fungsi peran -> hex."""
    return "\n".join(
        f'<path fill="{warna(p)}"{" fill-rule=" + chr(34) + "evenodd" + chr(34) if r == "evenodd" else ""} d="{d}"/>'
        for p, d, r in jalur
    )


def svg(w, h, isi, judul):
    w, h = angka(w), angka(h)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
            f"<title>{escape(judul)}</title>\n{isi}\n</svg>\n")


def _susun(logo, susunan, varian):
    """(lebar, tinggi, jalur) satu susunan."""
    if susunan in ("simbol", "simbol-kecil"):
        return 256, 256, logo.simbol(varian, susunan == "simbol-kecil")
    huruf = logo.huruf(ringkas=susunan == "ringkas")
    hx0, hy0, hx1, hy1 = batas(huruf)
    if susunan == "nama":
        return hx1 - hx0 + 2 * TEPI, hy1 - hy0 + 2 * TEPI, taruh(huruf, 1, TEPI - hx0, TEPI - hy0)
    simbol = logo.simbol(varian)
    x0, y0, x1, y1 = batas(simbol)
    if susunan == "mendatar":
        s = TINGGI / (y1 - y0)
        lebar, sela = (x1 - x0) * s, TINGGI * 0.24
        k = min(1, TINGGI * 0.8 / (hy1 - hy0))   # nama tidak lebih tinggi dari 80% simbol
        jalur = taruh(simbol, s, TEPI - x0 * s, TEPI - y0 * s)
        jalur += taruh(huruf, k, TEPI + lebar + sela - hx0 * k, TEPI + TINGGI / 2 - (hy0 + hy1) / 2 * k)
        return 2 * TEPI + lebar + sela + (hx1 - hx0) * k, 2 * TEPI + TINGGI, jalur
    # bersusun dan ringkas: simbol di tengah atas, tinggi sepertiga lebar nama
    lh, th = hx1 - hx0, hy1 - hy0
    ts = lh * 0.4
    s = ts / (y1 - y0)
    ls = (x1 - x0) * s
    w = 2 * TEPI + max(lh, ls)
    sela = ts * 0.2
    jalur = taruh(simbol, s, w / 2 - (x0 + x1) / 2 * s, TEPI - y0 * s)
    jalur += taruh(huruf, 1, w / 2 - (hx0 + hx1) / 2, TEPI + ts + sela - hy0)
    return w, 2 * TEPI + ts + sela + th, jalur


def buat(logo, susunan, varian):
    w, h, jalur = _susun(logo, susunan, varian)
    judul = logo.data["baris"][0]["teks"] if susunan == "ringkas" else logo.nama
    return svg(w, h, gambar(jalur, lambda p: logo.hex(varian, p)), judul)


def ikon(logo, sisi, varian, isi, sudut=0, kecil=False):
    """Simbol di atas latar penuh. `isi` = jari-jari lingkaran pembungkus simbol dibanding setengah sisi."""
    simbol = logo.simbol(varian, kecil)
    x0, y0, x1, y1 = batas(simbol)
    s = sisi * isi / ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    jalur = taruh(simbol, s, sisi / 2 - (x0 + x1) / 2 * s, sisi / 2 - (y0 + y1) / 2 * s)
    rx = f' rx="{angka(sudut)}"' if sudut else ""
    latar = f'<rect width="{sisi}" height="{sisi}"{rx} fill="{logo.hex(varian, "latar")}"/>\n'
    return svg(sisi, sisi, latar + gambar(jalur, lambda p: logo.hex(varian, p)), logo.nama)


def favicon(logo):
    """SVG yang mengikuti tema terang atau gelap peramban."""
    jalur = logo.simbol("terang", kecil=True)
    peran = list(dict.fromkeys(p for p, _, _ in jalur))
    gaya = lambda v: "".join(f".p{i}{{fill:{logo.hex(v, p)}}}" for i, p in enumerate(peran))
    isi = f"<style>{gaya('terang')}@media(prefers-color-scheme:dark){{{gaya('gelap')}}}</style>\n"
    isi += "\n".join(f'<path class="p{peran.index(p)}" fill-rule="{r}" d="{d}"/>' for p, d, r in jalur)
    return svg(256, 256, isi, logo.nama)


def luminans(h):
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def rasio(a, b):
    """Rasio kontras WCAG."""
    x, y = sorted((luminans(a), luminans(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)
