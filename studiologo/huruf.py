"""Mengubah nama di logo.json menjadi garis luar: master/nama.svg."""
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from .bentuk import angka, batas, ubah
from .data import FONT, Galat

TINGGI_HURUF = 150   # tinggi huruf besar baris pertama
BAWAAN = {"tebal": "EncodeSansSemiExpanded-Bold.ttf", "sangat-tebal": "EncodeSansSemiExpanded-ExtraBold.ttf",
          "biasa": "EncodeSansSemiExpanded-Regular.ttf"}


def _font(logo, nama):
    f = FONT / BAWAAN[nama] if nama in BAWAAN else logo.folder / nama
    if not f.is_file():
        raise Galat(f"Font tidak ditemukan: {f}")
    return f


def _baris(berkas, teks, tinggi, spasi):
    """Jalur per huruf. Kerning mengikuti font; spasi = tambahan per huruf dibanding tinggi huruf."""
    ttf = TTFont(berkas)
    besar = getattr(ttf["OS/2"], "sCapHeight", 0) or ttf["head"].unitsPerEm * 0.7
    s = tinggi / besar
    buf = hb.Buffer()
    buf.add_str(teks)
    buf.guess_segment_properties()
    hb.shape(hb.Font(hb.Face(hb.Blob.from_file_path(str(berkas)))), buf, {"kern": True, "liga": False})
    glif, urut, x, hasil = ttf.getGlyphSet(), ttf.getGlyphOrder(), 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        if info.codepoint == 0:
            raise Galat(f'Font {berkas.name} tidak punya semua huruf pada "{teks}"')
        pena = SVGPathPen(glif, ntos=angka)
        glif[urut[info.codepoint]].draw(TransformPen(pena, (s, 0, 0, -s, x + pos.x_offset * s, -pos.y_offset * s)))
        if pena.getCommands():
            hasil.append(pena.getCommands())
        x += pos.x_advance * s + spasi * tinggi
    return hasil


def buat_nama(logo):
    """Isi nama.svg. spasi "rata" merenggangkan baris agar selebar baris pertama."""
    jalur, y, lebar = [], 0, None
    for i, b in enumerate(logo.data["baris"]):
        tinggi = TINGGI_HURUF * b.get("tinggi", 1)
        font, spasi = _font(logo, b.get("font", "sangat-tebal")), b.get("spasi", 0)
        ukur = lambda sp: batas([(0, d, 0) for d in _baris(font, b["teks"], tinggi, sp)])
        if spasi == "rata":
            if lebar is None:
                raise Galat('"spasi": "rata" hanya untuk baris kedua dan seterusnya')
            x0, _, x1, _ = ukur(0)
            spasi = (lebar - (x1 - x0)) / max(1, len(b["teks"]) - 1) / tinggi
            if not 0 <= spasi <= 0.6:
                raise Galat(f'Baris "{b["teks"]}" tidak bisa diratakan dengan wajar; ubah "tinggi" atau isi "spasi" dengan angka')
        huruf = _baris(font, b["teks"], tinggi, spasi)
        x0, _, x1, _ = batas([(0, d, 0) for d in huruf])
        lebar = lebar or x1 - x0
        y += tinggi + (TINGGI_HURUF * logo.data.get("jarak_baris", 0.36) if i else 0)
        jalur += [(b["peran"], d, -x0, y) for d in huruf]
    jalur = [(p, ubah(d, 1, dx, dy), "nonzero") for p, d, dx, dy in jalur]
    x0, y0, x1, y1 = batas(jalur)
    isi = "\n".join(f'<path data-peran="{p}" d="{ubah(d, 1, -x0, -y0)}"/>' for p, d, _ in jalur)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {angka(x1 - x0)} {angka(y1 - y0)}">\n{isi}\n</svg>\n'
