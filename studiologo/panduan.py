"""PDF vektor untuk percetakan dan Panduan Logo (A4)."""
import re
from html import escape as e

from . import bentuk
from .data import SUSUNAN, VARIAN
from .peramban import buka, gaya_font, tanpa_ukuran

UKURAN = {"mendatar": ("lebar 35 mm", "lebar 160 px"), "bersusun": ("lebar 25 mm", "lebar 100 px"),
          "ringkas": ("lebar 18 mm", "lebar 64 px"), "simbol": ("tinggi 8 mm", "tinggi 48 px")}
JUDUL = {"mendatar": ("Mendatar (utama)", "Kop surat, papan nama, spanduk"), "bersusun": ("Bersusun", "Bidang yang hampir persegi"),
         "ringkas": ("Ringkas", "Ruang sempit, bila nama lengkap ada di dekatnya"), "simbol": ("Simbol", "Foto profil, ikon, stiker")}
LATAR = {"terang": ("Terang", "Latar putih atau sangat muda"), "gelap": ("Gelap", "Latar tua"),
         "hitam": ("Hitam", "Fotokopi, stempel, stiker potong"), "putih": ("Putih", "Satu warna di atas foto atau warna yang tenang")}


def berkas(logo):
    return [f"cetak-pdf/{v}/{j}-{v}.pdf" for v in VARIAN for j in SUSUNAN] + ["Panduan-Logo.pdf"]


def _halaman(logo):
    tua, muda = logo.hex("gelap", "latar"), logo.hex("terang", "latar")
    teks_gelap = logo.hex("gelap", logo.data["baris"][0]["peran"])
    s = {(j, v): bentuk.buat(logo, j, v) for j in SUSUNAN for v in VARIAN}
    g = lambda j, v, w, gaya="": f'<div class=g style="width:{w}mm;{gaya}">{tanpa_ukuran(s[j, v])}</div>'
    pas = lambda j, v, w, t: g(j, v, min(w, t * bentuk_rasio(s[j, v])))
    kotak = lambda isi, judul, ket="", bg=muda, t=44: (
        f'<div><div class=k style="background:{bg};height:{t}mm">{isi}</div><div class=c><b>{judul}</b>{ket}</div></div>')
    p = logo.data.get("panduan", {})
    css = f"""{gaya_font()}@page{{size:210mm 297mm;margin:0}}*{{box-sizing:border-box;-webkit-print-color-adjust:exact}}
body{{margin:0;font:10pt/1.5 S;color:#222}}.h{{width:210mm;height:297mm;padding:20mm;position:relative;overflow:hidden;break-after:page}}
.h:last-child{{break-after:auto}}h1{{font:800 21pt/1.2 S;margin:0 0 4mm}}h2{{font:700 12pt/1.3 S;margin:8mm 0 3mm}}p{{margin:0 0 3mm;max-width:150mm}}
.g svg{{display:block;width:100%;height:auto;overflow:visible}}.b{{display:grid;gap:5mm}}
.k{{display:flex;align-items:center;justify-content:center;border:.25mm solid #d5d8dd;overflow:hidden}}
.c{{font-size:9pt;line-height:1.4;margin-top:1.5mm}}.c b{{display:block;font-size:10pt}}.n{{position:absolute;right:20mm;bottom:10mm;font-size:9pt;color:#666}}
table{{border-collapse:collapse;width:100%;font-size:9pt}}th,td{{text-align:left;padding:1.8mm 2mm;border-bottom:.25mm solid #d5d8dd}}th{{font-weight:700;color:#555}}"""
    h = [f"""<section class=h style="background:{tua};color:{teks_gelap};display:flex;flex-direction:column;justify-content:space-between">
<div style="font:700 12pt S">Panduan pemakaian logo</div>{pas("mendatar", "gelap", 150, 60)}<p style="margin:0">{e(p.get("kalimat", logo.nama))}</p></section>"""]
    if p.get("alasan"):
        butir = "".join(f'<h2>{e(a["judul"])}</h2><p>{e(a["isi"])}</p>' for a in p["alasan"])
        h.append(f'<section class=h><h1>Alasan bentuk</h1><div class=b style="grid-template-columns:75mm 1fr;gap:12mm;align-items:start;margin-top:10mm">'
                 f'{g("simbol", "terang", 75)}<div>{butir}</div></div></section>')
    dua = "grid-template-columns:1fr 1fr"
    susun = "".join(kotak(pas(j, "terang", 68, 34), *JUDUL[j]) for j in JUDUL)
    latar = "".join(kotak(pas("mendatar", v, 62, 22), *LATAR[v], bg={"terang": muda, "gelap": tua, "hitam": "#fff", "putih": "#5b6472"}[v], t=30) for v in VARIAN)
    h.append(f'<section class=h><h1>Pilih susunan, lalu pilih warna</h1><h2>Susunan</h2><div class=b style="{dua}">{susun}</div>'
             f'<h2>Warna menurut latar</h2><div class=b style="{dua}">{latar}</div></section>')

    # ruang kosong = seperempat tinggi simbol, dihitung dari tepi gambar, bukan dari tepi berkas
    lebar, _ = _ukuran(s["mendatar", "terang"])
    u = min(96, 34 * bentuk_rasio(s["mendatar", "terang"])) / lebar
    ruang, sisa = bentuk.TINGGI / 4 * u, (bentuk.TINGGI / 4 - bentuk.TEPI) * u
    teks_ruang = f"{ruang:.1f}".replace(".", ",")
    kosong = f'<div style="padding:{sisa:.2f}mm;border:.3mm dashed #666;width:max-content;background:{muda}">{g("mendatar", "terang", lebar * u)}</div>'
    ukuran = UKURAN | {k: tuple(v) for k, v in logo.data.get("ukuran_minimum", {}).items()}
    baris_ukuran = "".join(f"<tr><td>{JUDUL[j][0]}</td><td>{e(ukuran[j][0])}</td><td>{e(ukuran[j][1])}</td></tr>" for j in JUDUL)
    rgb = lambda x: " ".join(str(int(x[i:i + 2], 16)) for i in (1, 3, 5))
    baris_warna = "".join(f'<tr><td><div style="width:16mm;height:6mm;background:{w["hex"]};border:.25mm solid #d5d8dd"></div></td><td>{e(w.get("nama", k))}</td>'
                          f'<td>{w["hex"].upper()}</td><td>{rgb(w["hex"])}</td><td>{e(w.get("untuk", ""))}</td></tr>' for k, w in logo.warna.items())
    h.append(f"""<section class=h><h1>Beri ruang, jaga ukuran dan warna</h1><h2>Ruang kosong</h2>
<p>Sisakan ruang kosong di semua sisi, paling sedikit seperempat tinggi simbol ({teks_ruang} mm pada contoh ini).</p>{kosong}
<h2>Ukuran terkecil</h2><table><tr><th>Susunan<th>Cetak<th>Layar</tr>{baris_ukuran}</table>
<p style="margin-top:3mm">Ukuran cetak adalah titik awal. Uji dulu di kertas, terutama untuk stempel dan bordir.</p>
<h2>Warna</h2><table><tr><th><th>Nama<th>HEX<th>RGB<th>Dipakai untuk</tr>{baris_warna}</table></section>""")
    S = lambda gaya, v="terang": g("mendatar", v, min(44, 18 * bentuk_rasio(s["mendatar", v])), gaya)
    salah = [(S("transform:scaleY(1.5)"), "Jangan ditarik", "Perbesar dari sudut", muda), (S("transform:rotate(-14deg)"), "Jangan dimiringkan", "Logo selalu mendatar", muda),
             (S("filter:hue-rotate(150deg) saturate(2)"), "Jangan diganti warnanya", "Pakai pilihan yang ada", muda),
             (S("filter:drop-shadow(1mm 1mm .7mm #0009)"), "Jangan diberi efek", "Tanpa bayangan, garis tepi, atau gradasi", muda),
             (S(""), "Jangan salah latar", "Di latar tua, pakai versi Gelap", tua),
             (S(""), "Jangan di pola ramai", "Beri bidang polos di belakang logo", "repeating-linear-gradient(45deg,#c9a15a 0 2mm,#7f8fa8 2mm 4mm,#e4e0d2 4mm 6mm)")]
    h.append(f"""<section class=h><h1>Jangan mengubah logo</h1><div class=b style="grid-template-columns:1fr 1fr 1fr">{"".join(kotak(i, j, k, b, 32) for i, j, k, b in salah)}</div>
<h2>Untuk percetakan</h2><table><tr><th>Pekerjaan<th>Berkas<th>Yang diperiksa</tr>
<tr><td>Spanduk, papan, brosur<td>PDF, versi Terang atau Gelap<td>Contoh warna sebelum dicetak banyak</tr>
<tr><td>Stempel, stiker potong<td>PDF, versi Hitam atau Putih<td>Celah tetap terbuka dan bagian tipis tidak hilang</tr>
<tr><td>Bordir<td>PDF, versi Terang atau Gelap<td>Baris kecil terbaca; bila tidak, pakai Simbol</tr>
<tr><td>Dokumen, media sosial<td>PNG<td>Pakai ukuran yang besar agar tidak pecah</tr></table>
<p style="margin-top:4mm">Warna berkas adalah RGB. Nilai CMYK dan Pantone ditetapkan bersama percetakan setelah melihat contoh cetak.</p></section>""")
    h = [x if i == 0 else x.replace("</section>", f"<div class=n>{i + 1}</div></section>") for i, x in enumerate(h)]
    return f'<!doctype html><html lang=id><meta charset=utf-8><title>Panduan Logo {e(logo.nama)}</title><style>{css}</style>{"".join(h)}</html>'


def _ukuran(svg):
    return tuple(map(float, re.search(r'viewBox="0 0 (\S+) ([^"]+)"', svg).groups()))


def bentuk_rasio(svg):
    w, h = _ukuran(svg)
    return w / h


def tulis(logo):
    with buka() as pg:
        for v in VARIAN:
            for j in SUSUNAN:
                s = bentuk.buat(logo, j, v)
                w = 100 if j == "simbol" else 200
                t = w / bentuk_rasio(s)
                pg.set_content(f"<title>{e(logo.nama)}</title><style>@page{{size:{w}mm {t:.3f}mm;margin:0}}html,body{{margin:0;overflow:hidden}}"
                               f"svg{{display:block;width:{w}mm;height:{t - .05:.3f}mm}}</style>{tanpa_ukuran(s)}")
                f = logo.paket / f"cetak-pdf/{v}/{j}-{v}.pdf"
                f.parent.mkdir(parents=True, exist_ok=True)
                pg.pdf(path=str(f), prefer_css_page_size=True, print_background=True)
        pg.set_content(_halaman(logo))
        pg.evaluate("document.fonts.ready")
        pg.pdf(path=str(logo.paket / "Panduan-Logo.pdf"), prefer_css_page_size=True, print_background=True)
    return len(berkas(logo))
