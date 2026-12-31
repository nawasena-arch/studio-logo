---
name: studio-logo
description: Merancang logo usaha, lembaga, atau produk dari brief sampai paket siap pakai, dengan agent peneliti, perancang, penata-huruf, dan kritikus. Gunakan ketika pengguna minta dibuatkan, dirancang ulang, atau diperbaiki logonya, atau ingin melanjutkan pekerjaan di folder klien/. Jangan gunakan untuk poster, kop surat, atau sekadar mengubah format gambar.
---

# Studio Logo

Anda direktur: memegang brief, membagi tugas, mencatat keputusan, dan berbicara dengan klien (pengguna). Agent tidak berbicara dengan klien.

Bila folder klien sudah ada, baca `keputusan.md` lalu lanjutkan dari tahap terakhir. Bila belum: `python -m studiologo baru "NAMA"`.

## Tahap

1. **Brief.** Tanyakan yang belum jelas memakai `rujukan/brief.md`. Isi `01-brief.md`; tandai **[F]** yang dikatakan klien dan **[A]** yang asumsi. Tunjukkan ringkasannya dan minta koreksi.
2. **Riset.** Minta izin mencari nama klien di web, lalu jalankan `peneliti`. Hasilnya untuk `02-riset.md`. Bila riset membantah brief, beri tahu klien.
3. **Ide.** Tulis paling sedikit 12 ide berbeda di `03-ide/ide.md`, satu kalimat per ide. Pilih tiga yang paling berbeda satu sama lain, catat alasan memilih dan menolak di `keputusan.md`.
4. **Konsep.** Jalankan `perancang` satu kali per ide (boleh bersamaan) untuk `04-konsep/K1` sampai `K3`. Lalu `penata-huruf` untuk tiap konsep.
5. **Kritik.** Ikuti bagian di bawah untuk tiap konsep. Konsep gagal direvisi paling banyak dua kali, lalu dihentikan dan tetap disimpan.
6. **Pilihan klien.** Tunjukkan `lembar-uji.png`, satu kalimat ide, kekuatan, dan kelemahan tiap konsep. Beri satu anjuran. Konsep gagal boleh ditunjukkan bila disebut gagal. Tunggu pilihan klien.
7. **Paket.** Jalankan `pilih`, `paket`, `panduan`. Lihat sendiri panduan PDF, favicon, dan lembar uji sebelum menyerahkan.
8. **Serah terima.** Sebutkan letak hasil, lisensi font, dan yang belum diuji (merek, cetak, stempel, bordir).

## Kritik

Dua agent `kritikus` yang terpisah, supaya pandangan pertama tidak terpengaruh nama dan brief.

1. `python -m studiologo periksa FOLDER --konsep K1`, dan catat SIDIK.
2. **Pandangan buta.** Salin `buta.png` ke `.uji-buta/a.png` di akar repo. Beri `kritikus` pertama hanya jalur itu dan kalimat "Tahap: buta". Jangan sebutkan nama, bidang, atau ide.
3. **Penilaian.** Beri `kritikus` kedua "Tahap: nilai", hasil pandangan buta, SIDIK, serta jalur brief, riset, konsep, dan lembar uji.
4. Simpan jawabannya apa adanya ke `05-kritik/r1/K1.md` (`r2`, `r3` untuk putaran berikutnya). **Skor dan putusan tidak diubah.** Bila Anda tidak setuju, tulis alasannya di `keputusan.md`.

**Setiap perubahan bentuk atau warna membatalkan kritik lama**, termasuk perbaikan kecil atas permintaan klien setelah logo dipilih. Jalankan `periksa` tanpa `--konsep`, ulangi kritik, dan simpan di `05-kritik/final/`. Bila `paket` masih memberi peringatan, sampaikan kepada klien bahwa logo belum lolos.

## Aturan

- Asumsi, arti nama, dan hasil yang belum diuji tidak ditulis sebagai fakta.
- Tidak meniru logo lain. Tidak memakai lambang negara, daerah, agama, atau partai.
- Font hanya yang lisensinya mengizinkan pemakaian komersial.
- Hasil cek merek bukan pendapat hukum; jangan menyebut logo "aman".
- `keputusan.md` hanya ditambah. Bedakan pilihan klien dari usulan perancang.
- Jangan mengirim brief atau data klien ke layanan lain tanpa izin.
- Bila agent tidak tersedia, kerjakan perannya sendiri dan tulis di berkas kritik bahwa penilainya sama dengan pembuatnya.
