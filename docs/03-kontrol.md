# Anggota 3 · Program kontrol IR

`lf_control` menerima tujuh pesan `LaserScan` dari `/ir/ir_1` sampai `/ir/ir_7`. Controller merata-ratakan intensitas lima sinar untuk setiap modul dan menerbitkan ketujuh angka tersebut di `/ir/reflectance`.

Intensitas 100 menghasilkan bobot gelap 0, intensitas 10 menghasilkan bobot gelap 1, dan nilai di antaranya menghasilkan bobot antara 0 dan 1. Posisi garis dihitung sebagai jumlah posisi setiap sensor dikali bobotnya, dibagi total bobot. Posisi positif menyebabkan robot berbelok ke kiri. Koreksi belok mengikuti posisi garis dan kecepatan maju. Pengendali mulai mengurangi kecepatan maju dan menaikkan kelengkungan belokan saat posisi garis bergeser lebih dari 12 mm dari tengah. Jika pantulan garis hilang sesaat, koreksi terakhir dipakai dengan 45% target kecepatan selama maksimal 0,12 detik sejak deteksi terakhir. Kehilangan garis yang bertahan lebih lama atau data sensor yang tidak diperbarui selama 0,30 detik membuat perintah maju dan putar menjadi nol.

Target maju dapat diubah saat node bekerja melalui parameter `forward_speed`, dengan rentang 0,0 hingga 0,50 m/s. Target maju dibatasi lebih lanjut pada kurva agar percepatan lateral perintah v × |ω| tidak melebihi 0,22 m/s². Gunakan angka desimal.

```bash
ros2 param set /line_follower forward_speed 0.08
```

Jalankan pengujian algoritma dari root repositori dengan perintah berikut.

```bash
PYTHONPATH=src/lf_control python3 -m unittest discover -s src/lf_control/test -v
```

[Lihat kode dan aset](../src/lf_control/lf_control) · [Kembali ke laporan](../LAPORAN.md)
