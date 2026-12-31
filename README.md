# Studio Logo

Alur kerja merancang logo, dari brief sampai paket siap pakai. Anda menggambar simbol sebagai SVG; alat ini membuat sisanya:

- lima susunan dalam empat warna (SVG, PNG, dan PDF vektor);
- favicon, ikon aplikasi, dan avatar;
- lembar uji: ukuran 16 px, satu warna, abu-abu, buta warna, dan kontras;
- panduan logo A4 berbahasa Indonesia.

Dengan [Claude Code](https://claude.com/claude-code), tahap perancangan bisa dibantu empat agent: peneliti, perancang, penata huruf, dan kritikus. Tanpa AI, semua perintah tetap berfungsi.

![Lembar uji logo contoh](contoh/Lirih%20Seduh/05-kritik/final/uji/lembar-uji.png)

*Lirih Seduh adalah usaha rekaan untuk contoh.* Hasil lengkapnya ada di [`contoh/Lirih Seduh`](contoh/Lirih%20Seduh), termasuk [panduan logonya](contoh/Lirih%20Seduh/07-paket/Panduan-Logo.pdf). Logo itu dipilih klien tetapi belum lolos kritik, dan sengaja ditampilkan bersama [kritik yang menggagalkannya](contoh/Lirih%20Seduh/05-kritik/r12/K2.md).

## Pemasangan

Perlu Python 3.10 atau lebih baru. Unduh atau clone repo ini, lalu buka terminal di foldernya.

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e .
.venv\Scripts\python -m playwright install chromium
.venv\Scripts\Activate.ps1
```

macOS dan Linux:
```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m playwright install chromium
```

Di Linux, bila Chromium gagal dibuka, jalankan `python -m playwright install --with-deps chromium`.

## Mulai cepat

```sh
python -m studiologo baru "Nama Klien"
```

1. Isi `klien/Nama Klien/logo.json`: nama, warna, dan peran warna.
2. Gambar simbol di `klien/Nama Klien/04-konsep/K1/simbol.svg` (aturannya di bawah).
3. Jalankan:

```sh
python -m studiologo huruf   "klien/Nama Klien" --konsep K1   # nama menjadi garis luar
python -m studiologo periksa "klien/Nama Klien" --konsep K1   # lembar uji
python -m studiologo pilih   "klien/Nama Klien" K1            # jadikan master final
python -m studiologo paket   "klien/Nama Klien"               # SVG, PNG, ikon
python -m studiologo panduan "klien/Nama Klien"               # PDF cetak dan panduan
```

Alat bertanya sebelum mengganti hasil lama. Tambahkan `--ya` untuk menyetujui langsung.

## Aturan SVG simbol

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
  <path data-peran="utama" fill="#46291A" d="..."/>
  <path data-peran="aksen" fill="#4B7A2B" d="..."/>
</svg>
```

- `viewBox` harus `0 0 256 256`; hanya `<path>`, tanpa `transform`, garis (`stroke`), atau gradasi.
- `data-peran` menghubungkan bidang dengan warna di `logo.json`. `fill` hanya untuk melihat gambar saat mengedit.

Berkas tambahan yang boleh dibuat di folder yang sama:

| Berkas | Kapan perlu |
|---|---|
| `simbol-kecil.svg` | Celah menutup pada 16–32 px |
| `simbol-mono.svg`, `simbol-kecil-mono.svg` | Bidang saling menumpuk sehingga menyatu dalam satu warna; buat lubangnya di sini |
| `logo.json` | Konsep ini memakai warna atau huruf lain |

`nama.svg` boleh disunting setelah dibuat, misalnya untuk merapikan jarak huruf. Menjalankan `huruf` lagi akan menggantinya.

## Isi `logo.json`

| Kunci | Arti |
|---|---|
| `nama` | Nama lengkap |
| `baris` | Baris nama: `teks`, `peran`, `font`, `tinggi` (dibanding baris pertama), `spasi` (angka, atau `"rata"` agar selebar baris pertama) |
| `jarak_baris` | Jarak antarbaris; bawaan 0,36 tinggi huruf |
| `warna` | Daftar warna: `hex`, `nama`, `untuk` |
| `varian` | Warna tiap peran di latar `terang` dan `gelap`; hitam dan putih dibuat otomatis |
| `di_atas` | Peran yang terletak di atas peran lain, untuk menghitung kontras. Contoh: `{"aksen": "utama"}` |
| `ikon.latar` | `gelap` atau `terang` untuk ikon aplikasi |
| `ukuran_minimum` | Mengganti ukuran bawaan. Contoh: `{"mendatar": ["lebar 40 mm", "lebar 180 px"]}` |
| `panduan` | `kalimat` di sampul dan daftar `alasan` (`judul`, `isi`) |

`font` diisi `biasa`, `tebal`, `sangat-tebal` (Encode Sans, ikut di repo), atau jalur berkas font dari folder klien. Pastikan lisensinya mengizinkan pemakaian komersial.

## Memakai Claude Code

Buka Claude Code di folder repo ini, lalu tulis misalnya:

> /studio-logo Rancang logo untuk rumah teh bernama Lirih Seduh

Claude memimpin sebagai direktur dan bertanya kepada Anda pada tahap brief dan pemilihan konsep. Kritikus lebih dulu melihat gambar tanpa mengetahui nama maupun briefnya. Alur ini menjalankan beberapa agent, jadi pemakaian tokennya lebih besar daripada percakapan biasa.

Semua keputusan disimpan di folder klien, sehingga pekerjaan bisa dilanjutkan di komputer lain.

## Kritik dan sidik

Setiap bentuk logo punya **sidik**, kode 12 huruf dari bentuk dan warnanya. `paket` dan `panduan` memberi peringatan bila belum ada kritik berputusan LOLOS untuk sidik itu. Bila bentuk atau warna berubah, kritik lama otomatis tidak berlaku.

## Batasan

- Bukan pemeriksaan hukum. Periksa merek di [PDKI](https://pdki-indonesia.dgip.go.id) sebelum mendaftarkan atau mencetak banyak.
- Berkas cetak berwarna RGB. CMYK dan Pantone ditetapkan bersama percetakan.
- Ukuran cetak terkecil adalah titik awal, bukan hasil uji di kertas.
- Jangan mengunggah data klien. Folder `klien/` sudah dikecualikan dari Git.

## Lisensi

Kode, dokumentasi, dan contoh: [MIT](LICENSE). Font Encode Sans: [SIL Open Font License 1.1](studiologo/font/OFL.txt). Logo yang Anda buat dengan alat ini tetap milik Anda.
