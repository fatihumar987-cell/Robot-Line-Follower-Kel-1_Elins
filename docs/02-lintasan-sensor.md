# Anggota 2 · Sirkuit dan sensor IR

Sirkuit `oval`, `segitiga`, dan `chicane` menggunakan garis hitam selebar 50 mm. Setiap sirkuit dibuat dari sambungan ruas lurus dan busur yang punya arah tangen sama di titik sambung. Pita berupa satu mesh tanpa celah. Lantai menahan roda dan pita dibaca oleh sensor dengan gaya kontak dimatikan.

![Peta sirkuit](images/peta-sirkuit.png)

| Sirkuit | Panjang | Radius terkecil |
|---|---:|---:|
| Oval | 7,61 m | 0,75 m |
| Segitiga | 6,10 m | 0,52 m |
| Chicane | 13,62 m | 0,54 m |

Model IR memakai intensitas pantulan nominal 100 untuk lantai dan 10 untuk garis hitam. Nilainya adalah satuan simulasi. Sensor terpasang 180 mm di depan poros roda, pada posisi lateral +60, +40, +20, 0, −20, −40, dan −60 mm. Posisi positif berada di sisi kiri robot.

Titik-titik garis tengah sirkuit terdapat di `src/lf_world/track_data/`. Jika geometri diubah, jalankan `python3 src/lf_world/generate_tracks.py` dari root repositori untuk memperbarui mesh, world, dan data garis tengah. Lebar pita dan daftar radius dapat diubah di skrip tersebut.

[Lihat kode dan aset](../src/lf_world/worlds) · [Kembali ke laporan](../LAPORAN.md)
