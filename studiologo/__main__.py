"""Perintah: python -m studiologo {baru,huruf,periksa,pilih,paket,panduan}"""
import argparse
import re
import shutil
import sys
from pathlib import Path

from . import huruf, paket, panduan, periksa
from .data import Galat, Logo

TEMPLAT = Path(__file__).parent / "templat" / "klien"


def setuju(tanya, ya):
    if ya:
        return
    try:
        jawab = input(f"{tanya} (y/T) ").strip().lower()
    except EOFError:
        jawab = ""
    if jawab not in ("y", "ya"):
        raise Galat("Dibatalkan; tidak ada yang diubah. Tambahkan --ya untuk menyetujui langsung.")


def timpa(berkas, ya):
    ada = [f for f in berkas if f.exists()]
    if ada:
        setuju(f"{len(ada)} berkas hasil lama akan diganti (contoh: {ada[0]}). Lanjut?", ya)


def baru(a):
    if not re.search(r"\w", a.nama) or re.search(r'[<>:"/\\|?*\x00-\x1f]', a.nama) or a.nama.strip(". ") != a.nama:
        raise Galat("Nama klien tidak bisa dipakai sebagai nama folder")
    tujuan = Path(a.di) / a.nama
    if tujuan.exists():
        raise Galat(f"Folder sudah ada: {tujuan}")
    shutil.copytree(TEMPLAT, tujuan)
    for d in ("03-ide", "04-konsep", "05-kritik", "07-paket/master"):
        (tujuan / d).mkdir(parents=True, exist_ok=True)
    print(f"Folder dibuat: {tujuan}\nIsi 01-brief.md dan logo.json, lalu gambar konsep di 04-konsep/K1/simbol.svg")


def buat_huruf(a):
    logo = Logo(a.folder, a.konsep)
    isi = huruf.buat_nama(logo)
    f = logo.master / "nama.svg"
    timpa([f], a.ya)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(isi, "utf-8", newline="\n")
    print(f"Nama dibuat: {f}")


def uji(a):
    logo = Logo(a.folder, a.konsep)
    tujuan = Path(a.keluar) if a.keluar else logo.folder / "05-kritik" / (a.konsep or "final") / "uji"
    timpa([tujuan / n for n in ("buta.png", "lembar-uji.png", "laporan.json")], a.ya)
    hasil = periksa.jalankan(logo, tujuan)
    for k in hasil["kontras"]:
        print(f'{"cukup " if k["cukup"] else "KURANG"} {k["rasio"]:5.2f}  {k["varian"]}: {k["peran"]} di atas {k["di_atas"]}')
    print(f'SIDIK: {hasil["sidik"]}\nLembar uji: {tujuan}')


def pilih(a):
    logo, akhir = Logo(a.folder, a.konsep), Logo(a.folder).master
    svg = sorted(logo.master.glob("*.svg"))
    logo.sidik(), logo.simbol(), logo.huruf()   # berhenti di sini bila master belum lengkap
    lama = sorted(akhir.glob("*.svg"))
    timpa(lama, a.ya)
    for f in lama:
        f.unlink()
    akhir.mkdir(parents=True, exist_ok=True)
    for f in svg:
        shutil.copyfile(f, akhir / f.name)
    sendiri = logo.master / "logo.json"
    if sendiri.exists():
        setuju(f"{a.konsep} punya logo.json sendiri. Ganti logo.json klien dengan isinya?", a.ya)
        shutil.copyfile(sendiri, logo.folder / "logo.json")
    print(f"{a.konsep} menjadi master di {akhir}. Catat pilihan ini di keputusan.md")


def peringatan(logo):
    f = logo.lolos()
    if f:
        print(f"Bentuk ini sudah lolos kritik: {f}")
    else:
        print(f"PERINGATAN: belum ada kritik LOLOS untuk bentuk ini (SIDIK: {logo.sidik()}).", file=sys.stderr)


def buat_paket(a):
    logo = Logo(a.folder)
    teks, png = paket.rencana(logo)
    timpa([logo.paket / f for f in (*teks, *png)], a.ya)
    print(f"{paket.tulis(logo, teks, png)} berkas dibuat di {logo.paket}")
    peringatan(logo)


def buat_panduan(a):
    logo = Logo(a.folder)
    timpa([logo.paket / f for f in panduan.berkas(logo)], a.ya)
    print(f"{panduan.tulis(logo)} PDF dibuat di {logo.paket}")
    peringatan(logo)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    u = argparse.ArgumentParser(prog="studiologo", description="Dari SVG master menjadi paket logo siap pakai.")
    sub = u.add_subparsers(required=True, metavar="PERINTAH")

    def tambah(nama, fungsi, bantuan, konsep=None):
        p = sub.add_parser(nama, help=bantuan, description=bantuan)
        p.set_defaults(fungsi=fungsi)
        if nama != "baru":
            p.add_argument("folder", help="folder klien")
            p.add_argument("--ya", action="store_true", help="setujui penggantian berkas tanpa ditanya")
        if konsep:
            p.add_argument("--konsep", metavar="K1", help="pakai 04-konsep/K1, bukan master final")
        return p

    p = tambah("baru", baru, "Membuat folder klien dari templat")
    p.add_argument("nama")
    p.add_argument("--di", default="klien", help="folder induk (bawaan: klien)")
    tambah("huruf", buat_huruf, "Mengubah nama menjadi garis luar (nama.svg)", True)
    tambah("periksa", uji, "Menguji kontras, ukuran kecil, dan keterbacaan", True).add_argument("--keluar", help="folder hasil")
    tambah("pilih", pilih, "Menjadikan satu konsep sebagai master final").add_argument("konsep", metavar="K1")
    tambah("paket", buat_paket, "Membuat SVG, PNG, dan ikon semua varian")
    tambah("panduan", buat_panduan, "Membuat PDF cetak dan panduan A4")
    a = u.parse_args(argv)
    try:
        a.fungsi(a)
    except Galat as e:
        print(f"Gagal: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
