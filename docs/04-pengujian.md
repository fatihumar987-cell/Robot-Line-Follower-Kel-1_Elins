# Anggota 4 · Pengujian Line Follower IR V3

Tujuh sensor IR virtual membaca pantulan dari pita hitam selebar 5 cm. Tiga sirkuit menggunakan pita kontinu dan sambungan lurus–busur dengan arah tangen yang sama. Kontrol mengurangi kecepatan di tikungan berdasarkan kelengkungan. Kecepatan maju perintah dibatasi 0,50 m/s dan batas percepatan lateral perintah adalah 0,22 m/s². Jika garis tetap hilang atau data IR tidak diperbarui, pengendali menghentikan perintah gerak.

## Dua putaran pada target 0,50 m/s

Pengujian dilakukan dengan ROS 2 Humble dan Gazebo Classic 11.10.2. Posisi awal standar adalah x = 0, y = 0, dan yaw = 0. Waktu adalah waktu simulasi. Simpangan diukur dari pusat robot di odometri ke garis tengah sirkuit. Batas tepi pita adalah 2,5 cm dari garis tengah.

| Sirkuit | Putaran 1 | Putaran 2 | Simpangan terbesar dari kedua putaran |
|---|---:|---:|---:|
| Oval | 17,60 s | 17,54 s | 0,77 cm |
| Segitiga | 15,28 s | 15,20 s | 1,18 cm |
| Chicane | 30,44 s | 30,42 s | 1,05 cm |

Dalam tiga uji tambahan, robot dimulai 2 cm di luar garis tengah dengan yaw 0,08 rad ke arah garis. Robot menyelesaikan satu putaran pada setiap sirkuit. Simpangan terbesar pada tiap uji sebesar 2,00 cm, tercatat sejak posisi awal. Pada seluruh uji, simpangan pusat robot berada dalam lebar pita.

## Pengujian fungsi

Empat paket colcon berhasil dibangun dan tujuh unit test program kontrol lulus. Jendela Gazebo menampilkan sirkuit chicane dan robot. Saat proses berjalan, perintah parameter 0,55 m/s ditolak, 0,0 m/s menghasilkan perintah maju dan putar nol, lalu parameter 0,50 m/s diterima kembali.

Batas 0,50 m/s berlaku pada setelan dan perintah ke penggerak. Odometri di Gazebo sempat mencapai 0,515 m/s pada uji dengan posisi awal bergeser. Kecepatan odometri mengikuti dinamika roda simulasi dan dapat berbeda sedikit dari perintah.

## Cara mengulang uji

Build workspace satu kali dari [panduan di README](../README.md). Dari root repositori, jalankan monitor di terminal kedua yang sudah melakukan source `install/setup.bash`.

```bash
python3 src/lf_bringup/uji_putaran.py --track chicane --laps 2
```

Jalankan peluncur di terminal pertama dengan pilihan sirkuit yang sama.

```bash
ros2 launch lf_bringup simulation.launch.py track:=chicane speed:=0.5
```

Untuk uji posisi awal bergeser, tambahkan `y:=-0.02 yaw:=0.08`. Ganti pilihan di kedua terminal untuk menguji oval dan segitiga. Monitor memproyeksikan posisi dari `/odom` ke garis tengah yang didefinisikan dalam CSV dan mencatat waktu simulasi serta jarak lateral maksimum.

[Kembali ke laporan](../LAPORAN.md)
