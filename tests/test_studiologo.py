import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from PIL import Image

from studiologo import bentuk, huruf, paket, panduan
from studiologo.__main__ import main
from studiologo.data import VARIAN, Galat, Logo, baca_master

AKAR = Path(__file__).parents[1]
CONTOH = AKAR / "contoh" / "Lirih Seduh"


@pytest.fixture
def klien(tmp_path):
    shutil.copytree(CONTOH, tmp_path / "klien uji")
    return tmp_path / "klien uji"


def ubah_json(folder, fungsi):
    f = folder / "logo.json"
    d = json.loads(f.read_text("utf-8"))
    fungsi(d)
    f.write_text(json.dumps(d), "utf-8")


def test_kontras_wcag():
    assert round(bentuk.rasio("#FFFFFF", "#0F1A2E"), 2) == 17.39
    assert round(bentuk.rasio("#000000", "#FFFFFF"), 2) == 21


def test_ubah_jalur():
    assert bentuk.batas([("a", bentuk.ubah("M0 0H10V20H0Z", 2, 5, -1), "")]) == (5, -1, 25, 39)
    busur = bentuk.batas([("a", bentuk.ubah("M0 50A50 50 0 0 1 100 50Z", 1, 0, 0), "")])
    assert busur == pytest.approx((0, 0, 100, 50), abs=0.05)


def test_angka():
    assert [bentuk.angka(v) for v in (-0.0001, 1.5, 10, -3.25)] == ["0", "1.5", "10", "-3.25"]


@pytest.mark.parametrize("isi, pesan", [
    ('<svg viewBox="0 0 100 100"><path data-peran="a" d="M0 0Z"/></svg>', "viewBox"),
    ('<svg viewBox="0 0 256 256"><rect width="9" height="9"/></svg>', "belum didukung"),
    ('<svg viewBox="0 0 256 256"><g transform="scale(2)"><path data-peran="a" d="M0 0Z"/></g></svg>', "transform"),
    ('<svg viewBox="0 0 256 256"><path d="M0 0Z"/></svg>', "data-peran"),
    ("<svg", "bukan SVG"),
])
def test_master_salah_ditolak(tmp_path, isi, pesan):
    f = tmp_path / "simbol.svg"
    f.write_text(isi.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" '), "utf-8")
    with pytest.raises(Galat, match=pesan):
        baca_master(f)


def test_warna_varian():
    logo = Logo(CONTOH)
    for v in VARIAN:
        dipakai = set(re.findall(r'<path fill="(#\w+)"', bentuk.buat(logo, "mendatar", v)))
        peran = {p for p, _, _ in logo.simbol(v) + logo.huruf()}
        assert dipakai == {logo.hex(v, p) for p in peran}
    assert set(re.findall(r'fill="(#\w+)"', bentuk.buat(logo, "mendatar", "hitam"))) == {"#000000"}


def test_semua_susunan_di_dalam_kanvas():
    logo = Logo(CONTOH)
    for j in ("mendatar", "bersusun", "ringkas", "simbol", "simbol-kecil", "nama"):
        w, h, jalur = bentuk._susun(logo, j, "terang")
        x0, y0, x1, y1 = bentuk.batas(jalur)
        assert x0 >= 0 and y0 >= 0 and x1 <= w and y1 <= h, j


def test_mono_dipakai_untuk_satu_warna(klien):
    m = klien / "07-paket/master"
    (m / "simbol-mono.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><path data-peran="utama" d="M0 0H9V9Z"/></svg>', "utf-8")
    logo = Logo(klien)
    assert len(logo.simbol("hitam")) == 1 and len(logo.simbol("terang")) == 2


def test_huruf_rata(klien):
    def atur(d):
        d["baris"] = [{"teks": "PANJANG", "peran": "nama"}, {"teks": "PENDEKNYA", "peran": "keterangan", "tinggi": 0.6, "spasi": "rata"}]
    ubah_json(klien, atur)
    (klien / "07-paket/master/nama.svg").write_text(huruf.buat_nama(Logo(klien)), "utf-8")
    jalur = Logo(klien).huruf()
    lebar = [bentuk.batas([j for j in jalur if j[0] == p]) for p in ("nama", "keterangan")]
    assert lebar[0][2] - lebar[0][0] == pytest.approx(lebar[1][2] - lebar[1][0], abs=0.1)


def test_huruf_tidak_tersedia(klien):
    ubah_json(klien, lambda d: d["baris"][0].update(teks="茶"))
    with pytest.raises(Galat, match="tidak punya"):
        huruf.buat_nama(Logo(klien))


def test_warna_tidak_terdaftar(klien):
    ubah_json(klien, lambda d: d["varian"]["terang"].update(aksen="ungu"))
    with pytest.raises(Galat, match="ungu"):
        Logo(klien)


def test_sidik_membatalkan_kritik(klien):
    shutil.rmtree(klien / "05-kritik")
    logo = Logo(klien)
    s = logo.sidik()
    f = klien / "05-kritik/final/K1.md"
    f.parent.mkdir(parents=True)
    f.write_text(f"# Kritik\n\nPUTUSAN: GAGAL\nSIDIK: {s}\n", "utf-8")
    assert logo.lolos() is None
    f.write_text(f"# Kritik\n\nPUTUSAN: LOLOS\nSIDIK: {s}\n", "utf-8")
    assert logo.lolos() == f
    ubah_json(klien, lambda d: d["warna"]["tanah"].update(hex="#112233"))
    assert Logo(klien).lolos() is None


def test_konsep_dan_master_bersidik_sama():
    assert Logo(CONTOH, "K2").sidik() == Logo(CONTOH).sidik()


def test_tidak_menimpa_tanpa_izin(klien, monkeypatch):
    f = klien / "07-paket/master/nama.svg"
    f.write_text("suntingan tangan", "utf-8")
    monkeypatch.setattr("builtins.input", lambda _: "")
    assert main(["huruf", str(klien)]) == 1
    assert f.read_text("utf-8") == "suntingan tangan"


def test_nama_folder_berbahaya(tmp_path):
    for nama in ("../luar", "a/b", "..", " "):
        assert main(["baru", nama, "--di", str(tmp_path / "k")]) == 1
    assert not (tmp_path / "luar").exists()


def test_alur_lengkap(tmp_path):
    """Dari templat sampai panduan, dengan nama yang memuat karakter khusus."""
    pypdf = pytest.importorskip("pypdf")
    assert main(["baru", "Uji & Coba", "--di", str(tmp_path)]) == 0
    k = tmp_path / "Uji & Coba"
    ubah_json(k, lambda d: d.update(nama="Uji <b> & Coba"))
    (k / "04-konsep/K1").mkdir()
    shutil.copy(CONTOH / "04-konsep/K1/simbol.svg", k / "04-konsep/K1")
    for p in (["huruf", str(k), "--konsep", "K1"], ["periksa", str(k), "--konsep", "K1"], ["pilih", str(k), "K1"],
              ["paket", str(k)], ["panduan", str(k)]):
        assert main(p) == 0, p
    logo = Logo(k)
    teks, png = paket.rencana(logo)
    for f in (*teks, *png, *panduan.berkas(logo), "ikon/web/favicon.ico"):
        assert (logo.paket / f).stat().st_size > 0, f
    for f, (_, px) in png.items():
        assert Image.open(logo.paket / f).width == px, f
    assert Image.open(logo.paket / "ikon/web/favicon.ico").info["sizes"] == {(16, 16), (32, 32), (48, 48)}
    assert Image.open(logo.paket / "varian/png/terang/simbol-terang-256px.png").getpixel((0, 0))[3] == 0
    for f in panduan.berkas(logo)[:-1]:
        assert len(pypdf.PdfReader(logo.paket / f).pages) == 1, f
    p = pypdf.PdfReader(logo.paket / "Panduan-Logo.pdf")
    assert len(p.pages) == 4
    assert [round(float(v) / 72 * 25.4) for v in p.pages[0].mediabox[2:]] == [210, 297]


def test_contoh_mutakhir():
    logo = Logo(CONTOH)
    teks, _ = paket.rencana(logo)
    for f, isi in teks.items():
        assert (logo.paket / f).read_text("utf-8") == isi, f"{f}: jalankan ulang paket pada contoh"


def test_tanpa_jalur_komputer():
    """Repo tidak boleh memuat jalur absolut milik komputer seseorang."""
    pola = re.compile(r"\b[A-Za-z]:[\\/](?![\\/])\w|/(?:Users|home)/\w")
    r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=AKAR, capture_output=True)
    if r.returncode:
        pytest.skip("bukan repo Git")
    for n in filter(None, r.stdout.decode().split("\0")):
        f = AKAR / n
        if f.is_file() and f.suffix not in (".png", ".pdf", ".ico", ".ttf") and f != Path(__file__):
            assert not pola.search(f.read_text("utf-8")), n
