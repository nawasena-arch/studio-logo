"""Uji logo: kontras, ukuran kecil, abu-abu, buta warna, buram, dan potongan lingkaran."""
import base64
import json
from html import escape

from . import bentuk
from .peramban import buka, gaya_font, potret, tanpa_ukuran

DEUTAN = ".367322 .860646 -.227968 0 0 .280085 .672501 .047413 0 0 -.01182 .04294 .968881 0 0 0 0 0 1 0"


def kontras(logo):
    """Kontras tiap peran terhadap bidang di bawahnya: latar, atau peran lain menurut "di_atas"."""
    simbol = {p for p, _, _ in logo.simbol()}
    kecil = {b["peran"] for b in logo.data["baris"]}
    hasil = []
    for v in ("terang", "gelap"):
        for p in [x for x in logo.data["varian"][v] if x in simbol | kecil]:
            bawah = logo.data.get("di_atas", {}).get(p, "latar")
            batas = 4.5 if p in kecil else 3
            r = round(bentuk.rasio(logo.hex(v, p), logo.hex(v, bawah)), 2)
            hasil.append({"varian": v, "peran": p, "di_atas": bawah, "rasio": r, "batas": batas, "cukup": r >= batas})
    return hasil


def _uri(b):
    return "data:image/png;base64," + base64.b64encode(b).decode()


def jalankan(logo, tujuan):
    """Menulis buta.png (hanya logo, untuk pandangan buta), lembar-uji.png, dan laporan.json."""
    tujuan.mkdir(parents=True, exist_ok=True)
    s = {(j, v): bentuk.buat(logo, j, v) for j in ("simbol", "simbol-kecil", "mendatar") for v in ("terang", "gelap", "hitam", "putih")}
    g = lambda j, v, w, gaya="": f'<div style="width:{w}px;{gaya}">{tanpa_ukuran(s[j, v])}</div>'
    latar = logo.hex("gelap", "latar")
    laporan = {"sidik": logo.sidik(), "kontras": kontras(logo)}
    dasar = (f"<meta charset=utf-8><style>{gaya_font()}body{{margin:0;background:#fff;font:15px S;color:#222}}"
             "svg{display:block;width:100%;height:auto}.r{display:flex;gap:36px;align-items:center;padding:24px;width:max-content}"
             ".k{text-align:center}.k>div,.k>img{margin:0 auto 10px}</style>")
    with buka() as pg:
        kecil = {n: _uri(potret(pg, s["simbol-kecil", "terang"], n, n, logo.hex("terang", "latar"))) for n in (16, 32)}
        def foto(isi, nama):
            pg.set_viewport_size({"width": 1700, "height": 900})
            pg.set_content(f'{dasar}<div id=x style="width:max-content">{isi}</div>')
            pg.evaluate("document.fonts.ready")
            pg.locator("#x").screenshot(path=str(tujuan / nama))
        titik = lambda n, w: f'<img src="{kecil[n]}" style="width:{w}px;display:block;image-rendering:pixelated">'
        foto(f'<div class=r>{g("simbol", "hitam", 420)}{g("simbol", "terang", 420)}{titik(32, 128)}{titik(16, 128)}</div>', "buta.png")
        k = lambda isi, ket: f"<div class=k>{isi}{ket}</div>"
        saring = f'<svg width=0 height=0 style="position:absolute"><filter id=d color-interpolation-filters=linearRGB><feColorMatrix values="{DEUTAN}"/></filter></svg>'
        lingkar = (f'<div style="width:150px;height:150px;border-radius:50%;overflow:hidden">'
                   f'{tanpa_ukuran(bentuk.ikon(logo, 1080, "gelap", 0.9))}</div>')
        baris = [k(g("simbol", "terang", 150), "Asli"), k(g("simbol", "hitam", 150), "Satu warna"),
                 k(g("simbol", "terang", 150, "filter:grayscale(1)"), "Abu-abu"), k(g("simbol", "terang", 150, "filter:url(#d)"), "Buta warna"),
                 k(g("simbol", "terang", 150, "filter:blur(6px)"), "Buram"), k(lingkar, "Avatar bundar"),
                 k(titik(32, 128), "32 px, diperbesar"), k(titik(16, 128), "16 px, diperbesar")]
        balik = [k(g("simbol", "hitam", 130, "transform:scaleX(-1)"), "Cermin"), k(g("simbol", "hitam", 130, "transform:rotate(180deg)"), "Putar 180°"),
                 k(g("simbol", "hitam", 130, "transform:rotate(90deg)"), "Putar 90°"), k(g("mendatar", "terang", 160), "Lebar 160 px"),
                 k(g("mendatar", "terang", 420), "Terang"), k(g("mendatar", "gelap", 420, f"background:{latar}"), "Gelap")]
        tabel = "".join(f'<div>{x["varian"]}: {escape(x["peran"])} di atas {escape(x["di_atas"])} <b>{x["rasio"]:.2f}</b> '
                        f'(batas {x["batas"]}) {"cukup" if x["cukup"] else "KURANG"}</div>' for x in laporan["kontras"])
        foto(f'{saring}<div class=r>{"".join(baris)}</div><div class=r>{"".join(balik)}</div>'
             f'<div style="padding:0 24px 24px;line-height:1.7"><b>Kontras</b>{tabel}</div>', "lembar-uji.png")
    (tujuan / "laporan.json").write_text(json.dumps(laporan, indent=2, ensure_ascii=False) + "\n", "utf-8", newline="\n")
    return laporan
