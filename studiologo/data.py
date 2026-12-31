"""Membaca dan memeriksa logo.json beserta SVG master."""
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

VARIAN = ("terang", "gelap", "hitam", "putih")
SUSUNAN = ("mendatar", "bersusun", "ringkas", "simbol", "nama")
HITAM, PUTIH = "#000000", "#FFFFFF"
FONT = Path(__file__).parent / "font"
SVG = "{http://www.w3.org/2000/svg}"


class Galat(Exception):
    """Kesalahan pada berkas pengguna; pesannya ditampilkan tanpa jejak kode."""


def baca_master(berkas, persegi=True):
    """Daftar (peran, d, fill-rule) dari SVG master, beserta ukuran viewBox."""
    try:
        akar = ET.parse(berkas).getroot()
    except FileNotFoundError:
        raise Galat(f"Berkas tidak ada: {berkas}") from None
    except ET.ParseError as e:
        raise Galat(f"{berkas} bukan SVG yang sah: {e}") from None
    try:
        kotak = [float(v) for v in akar.get("viewBox", "").replace(",", " ").split()]
    except ValueError:
        kotak = []
    if len(kotak) != 4 or kotak[:2] != [0, 0]:
        raise Galat(f'{berkas}: viewBox harus diawali "0 0"')
    if persegi and kotak[2:] != [256, 256]:
        raise Galat(f'{berkas}: viewBox simbol harus "0 0 256 256"')
    hasil = []
    for el in akar.iter():
        tag = el.tag.replace(SVG, "") if isinstance(el.tag, str) else ""
        if tag in ("", "svg", "g", "title", "desc"):
            if el.get("transform"):
                raise Galat(f"{berkas}: transform belum didukung; terapkan dulu ke jalurnya")
            continue
        if tag != "path":
            raise Galat(f"{berkas}: <{tag}> belum didukung; ubah semua bentuk menjadi <path>")
        if el.get("transform"):
            raise Galat(f"{berkas}: transform belum didukung; terapkan dulu ke jalurnya")
        if not el.get("data-peran") or not el.get("d"):
            raise Galat(f"{berkas}: setiap <path> perlu data-peran dan d")
        hasil.append((el.get("data-peran"), el.get("d"), el.get("fill-rule", "nonzero")))
    if not hasil:
        raise Galat(f"{berkas}: tidak berisi <path>")
    return hasil, kotak[2:]


class Logo:
    """Data satu logo. `konsep` (misalnya K1) memakai 04-konsep/K1 sebagai master."""

    def __init__(self, folder, konsep=None):
        self.folder = Path(folder)
        self.konsep = konsep
        if konsep and not re.fullmatch(r"[A-Za-z0-9_-]+", konsep):
            raise Galat(f"Nama konsep tidak sah: {konsep}")
        self.master = self.folder / "04-konsep" / konsep if konsep else self.folder / "07-paket" / "master"
        self.paket = self.folder / "07-paket"
        sendiri = self.master / "logo.json"
        berkas = sendiri if konsep and sendiri.exists() else self.folder / "logo.json"
        try:
            self.data = json.loads(berkas.read_text("utf-8"))
        except FileNotFoundError:
            raise Galat(f"Berkas tidak ada: {berkas}") from None
        except json.JSONDecodeError as e:
            raise Galat(f"{berkas} bukan JSON yang sah: {e}") from None
        self._periksa(berkas)
        self.nama = self.data["nama"]
        self.warna = self.data["warna"]

    def _periksa(self, berkas):
        d = self.data
        for k in ("nama", "baris", "warna", "varian"):
            if not d.get(k):
                raise Galat(f'{berkas}: "{k}" belum diisi')
        for k, v in d["warna"].items():
            if not re.fullmatch(r"#[0-9A-Fa-f]{6}", v.get("hex", "")):
                raise Galat(f'{berkas}: warna "{k}" perlu "hex" seperti #1A2B3C')
        for v in ("terang", "gelap"):
            if v not in d["varian"]:
                raise Galat(f'{berkas}: varian "{v}" belum ada')
            if "latar" not in d["varian"][v]:
                raise Galat(f'{berkas}: varian "{v}" perlu "latar"')
            for peran, w in d["varian"][v].items():
                if w not in d["warna"]:
                    raise Galat(f'{berkas}: varian "{v}", peran "{peran}" memakai warna "{w}" yang tidak terdaftar')
        for b in d["baris"]:
            if not b.get("teks") or not b.get("peran"):
                raise Galat(f'{berkas}: setiap baris perlu "teks" dan "peran"')

    def hex(self, varian, peran):
        if varian == "hitam":
            return PUTIH if peran == "latar" else HITAM
        if varian == "putih":
            return HITAM if peran == "latar" else PUTIH
        try:
            return self.warna[self.data["varian"][varian][peran]]["hex"].upper()
        except KeyError:
            raise Galat(f'Peran "{peran}" dipakai di SVG tetapi tidak punya warna pada varian "{varian}"') from None

    def simbol(self, varian="terang", kecil=False):
        """Master simbol yang tepat: -mono untuk satu warna, -kecil untuk ukuran kecil, bila tersedia."""
        dasar = "simbol-kecil" if kecil and (self.master / "simbol-kecil.svg").exists() else "simbol"
        mono = self.master / f"{dasar}-mono.svg"
        return baca_master(mono if varian in ("hitam", "putih") and mono.exists() else self.master / f"{dasar}.svg")[0]

    def huruf(self, ringkas=False):
        """Jalur nama; ringkas = baris pertama saja."""
        jalur, _ = baca_master(self.master / "nama.svg", persegi=False)
        utama = self.data["baris"][0]["peran"]
        return [j for j in jalur if j[0] == utama] if ringkas else jalur

    def sidik(self):
        """Tanda bentuk dan warna. Berubah bila logo berubah, sehingga kritik lama tidak berlaku lagi."""
        isi = [self.data["warna"], self.data["varian"]]
        isi[0] = {k: v["hex"].upper() for k, v in isi[0].items()}
        for n in ("simbol", "simbol-kecil", "simbol-mono", "simbol-kecil-mono", "nama"):
            f = self.master / f"{n}.svg"
            if f.exists():
                isi.append([n, baca_master(f, persegi=n != "nama")[0]])
        return hashlib.sha256(json.dumps(isi, sort_keys=True).encode()).hexdigest()[:12]

    def lolos(self):
        """Berkas kritik yang meloloskan bentuk ini, atau None."""
        s = self.sidik()
        for f in sorted((self.folder / "05-kritik").rglob("*.md")):
            t = f.read_text("utf-8")
            if re.search(rf"^SIDIK:\s*{s}\s*$", t, re.M) and re.search(r"^PUTUSAN:\s*LOLOS\s*$", t, re.M):
                return f
        return None
