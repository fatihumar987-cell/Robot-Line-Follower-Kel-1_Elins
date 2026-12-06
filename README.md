# Robot-Line-Follower-Kel-1_Elins

**Kelompok 1 | Elektronika dan Instrumentasi | Universitas Gadjah Mada**

Repository tugas Robotika untuk merancang robot Line Follower (LF), membuat lintasan, melakukan tuning kontrol, menjalankan simulasi, dan mendokumentasikan hasil pengujian.

## Tujuan
- Membuat model robot LF dan lintasan yang sesuai.
- Mengembangkan serta menguji kontrol agar robot dapat mengikuti garis.
- Mendokumentasikan parameter tuning, hasil simulasi, dan kontribusi anggota.

## Struktur repository

| Folder / file | Isi |
| --- | --- |
| `robot/` | Model robot, kode kontrol, dan aset robot |
| `maps/` | Model lintasan dan aset lingkungan |
| `config/` | Parameter tuning dan konfigurasi simulasi |
| `docker/` | Environment Docker dan petunjuk setup (jika memungkinkan) |
| `docs/` | Laporan Markdown dan dokumentasi pengujian |
| `README.md` | Ringkasan proyek dan panduan kolaborasi |

## Tahapan pengerjaan

- [x] Membuat repository dan struktur awal
- [ ] Menambahkan seluruh anggota sebagai collaborator
- [x] Menyiapkan environment simulasi pada container pengujian
- [x] Membuat model robot LF V3 dan uji manual
- [ ] Membuat lintasan
- [ ] Implementasi kontrol dan tuning
- [ ] Pengujian simulasi
- [ ] Menyelesaikan laporan Markdown
- [ ] Membuat video demonstrasi

## Cara menjalankan simulasi

ROS 2 Humble + Gazebo Classic 11.10.2. Model V3 berhasil tampil dan kontrol keyboard dilaporkan berjalan pada container `line_follower_sim`. Panduan: [Tutorial pemasangan dan integrasi](docs/tutorial_simulasi.md). Paket robot: [lf_description](robot/lf_description/README.md).

## Anggota dan pembagian tugas

| Anggota | Nama | Tanggung jawab utama | Hasil yang diserahkan | Ketergantungan |
| --- | --- | --- | --- | --- |
| 1 — Model robot | Fatih Umar Haqqoni | URDF, roda, joint, fisika, penggerak differential drive | Model robot yang dapat bergerak berdasarkan perintah kecepatan | Koordinasi posisi kamera dengan anggota 2 |
| 2 — Lintasan dan sensor | Muhammad Daffa Khalif Rahesa | World Gazebo, garis, sensor kamera virtual | Lintasan dapat dimuat dan citra garis tersedia | Model robot anggota 1 |
| 3 — Program kontrol | Radith Rahmana Putra | Deteksi garis, algoritma kontrol, pengaturan kecepatan | Node ROS 2 yang menghasilkan perintah gerak otomatis | Format data sensor dan perintah gerak disepakati |
| 4 — Integrasi dan pengujian | CHRISTOPHER ABEL NATHANIEL | Launch, bridge/remapping bila diperlukan, pengujian, penyusunan README dan laporan | Simulasi dapat dijalankan dengan satu perintah, hasil uji dan dokumentasi lengkap | Hasil anggota 1–3 |

## Panduan kontribusi

1. Clone repository setelah menerima undangan collaborator.
2. Buat branch sesuai tugas, misalnya `feat/robot-model` atau `feat/line-map`.
3. Simpan file pada folder yang sesuai dan gunakan nama file yang konsisten.
4. Commit pekerjaan yang benar-benar dilakukan dengan akun masing-masing.
5. Push branch dan buat pull request ke `main` agar perubahan dapat ditinjau bersama.

```bash
git clone https://github.com/fatihumar987-cell/Robot-Line-Follower-Kel-1_Elins.git
cd Robot-Line-Follower-Kel-1_Elins
git switch -c feat/nama-tugas
# Setelah mengerjakan tugas:
git add <file-yang-diubah>
git commit -m "Jelaskan perubahan"
git push -u origin feat/nama-tugas
```

## Laporan dan video

- Laporan: [docs/laporan.md](docs/laporan.md)
- Video demonstrasi: tautan akan ditambahkan setelah video dibuat dan lokasi pengumpulan dipastikan.

**Status:** Model V3 dan kendali manual tersedia. Line map final, sensor kamera, kontrol otomatis, tuning dan pengujian integrasi belum selesai.
