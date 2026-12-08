# Laporan Robot Line Follower — Kelompok 5

Elektronika dan Instrumentasi — Universitas Gadjah Mada

## 1. Anggota kelompok dan pembagian tugas

| Anggota | Pembagian tugas |
|---|---|
| Fatih Umar | Model robot URDF |
| Muhammad Daffa | Program kontrol |
| Christopher Abel | Lintasan dan sensor |
| Radith Rahmana | Integrasi dan pengujian |

## 2. Pendahuluan dan tujuan

Robot *line follower* mengikuti garis pada permukaan lantai dengan mengoreksi arah geraknya saat posisi garis berubah terhadap sensor. Pada proyek ini, garis hitam dilacak dengan sensor pantulan inframerah (IR) virtual. Pengujian dilakukan di Gazebo melalui ROS 2.

Tujuan proyek ini adalah membuat robot yang mampu menyelesaikan satu putaran atau lebih pada sirkuit oval, segitiga, dan chicane. Target kecepatan harus dapat diatur dari 0,0 sampai 0,50 m/s. Kinerja dinilai dari waktu putaran dan simpangan pusat robot terhadap garis tengah lintasan.

## 3. Desain robot dan lintasan

Robot menggunakan dua roda penggerak berdiameter 56 mm dengan jarak antarpusat 170 mm. Kedua roda dapat bergerak dengan kecepatan berbeda untuk membelokkan robot. Caster depan membantu menopang badan robot. Tujuh sensor IR virtual dipasang berjajar 180 mm di depan poros roda, dengan jarak 20 mm antarsensor.

Garis hitam memiliki lebar 5 cm. Pada model Gazebo, nilai pantulan nominal lantai terang adalah 100 dan nilai pantulan garis hitam adalah 10. Nilai tersebut adalah satuan simulasi. Susunan sensor memanfaatkan perbedaan pantulan untuk memperkirakan letak garis relatif terhadap robot.

| Sirkuit | Karakter lintasan | Panjang |
|---|---|---:|
| Oval | Ruas lurus panjang dengan tikungan lebar | 7,61 m |
| Segitiga | Tiga tikungan membulat dengan radius berbeda | 6,10 m |
| Chicane | Perubahan arah belok kiri–kanan dan ruas lurus panjang | 13,62 m |

![Peta sirkuit dan posisi awal robot](docs/images/peta-sirkuit.png)

[Rincian model robot](docs/01-model.md) · [Rincian lintasan dan sensor](docs/02-lintasan-sensor.md)

## 4. Environment dan metode simulasi

Proyek menggunakan Ubuntu 22.04, ROS 2 Humble, Gazebo Classic 11.10.2, dan colcon. Paket `lf_description` berisi model robot, `lf_world` berisi lintasan, `lf_control` menjalankan pengendali, dan `lf_bringup` mengintegrasikan ketiganya. Contoh perintah setelah lingkungan dan workspace disiapkan ada di bawah.

```bash
ros2 launch lf_bringup simulation.launch.py track:=chicane speed:=0.5
```

1. Robot ditempatkan di titik awal standar dengan posisi (0, 0) m dan arah 0 rad menghadap +X.
2. Setiap sirkuit dijalankan selama dua putaran berturut-turut pada target 0,50 m/s.
3. Monitor membaca `/odom`, memproyeksikan posisi robot ke garis tengah lintasan, lalu mencatat waktu putaran dan simpangan maksimum. Pusat robot dinilai berada di dalam pita jika simpangannya tidak melebihi 2,50 cm.
4. Setiap sirkuit diuji satu putaran tambahan dengan posisi awal bergeser 2 cm dan arah awal 0,08 rad menuju garis. Perubahan target saat simulasi berjalan juga diuji.

[Panduan instalasi dan build](README.md) · [Langkah mengulang pengujian](docs/04-pengujian.md)

## 5. Algoritma kontrol dan tuning

Node pengendali menerima intensitas pantulan dari ketujuh sensor. Intensitas tiap modul dirata-ratakan dari sinar yang valid, lalu dikonversi menjadi bobot gelap. Pantulan yang mendekati nilai garis hitam mendapat bobot lebih besar. Perkiraan posisi garis dihitung dari jumlah posisi sensor dikali bobot masing-masing, dibagi jumlah bobot.

Posisi garis positif menghasilkan koreksi ke kiri, sedangkan posisi negatif menghasilkan koreksi ke kanan. Perintah maju dan putar diterbitkan melalui `/cmd_vel`. Kecepatan maju diturunkan ketika garis mendekati tepi susunan sensor. Pembatas tambahan menjaga hasil kali kecepatan maju dan besar kecepatan sudut pada perintah tetap di bawah atau sama dengan 0,22 m/s².

| Parameter tuning | Nilai | Fungsi |
|---|---:|---|
| Target maju bawaan | 0,25 m/s | Kecepatan awal jika argumen `speed` tidak diisi |
| Rentang target maju | 0,0–0,50 m/s | Dapat diubah lewat `forward_speed` |
| Awal perlambatan berbasis simpangan | 12 mm | Koreksi diperkuat saat garis bergeser lebih jauh |
| Masa toleransi kehilangan garis | 0,12 s | Koreksi terakhir dipakai pada kecepatan rendah selama kehilangan sesaat |
| Batas usia pembacaan sensor | 0,30 s | Perintah gerak menjadi nol saat data kedaluwarsa |

[Rincian pengendali dan unit test](docs/03-kontrol.md)

## 6. Hasil pengujian dan pembahasan

| Sirkuit | Putaran 1 | Putaran 2 | Simpangan maksimum dari garis tengah |
|---|---:|---:|---:|
| Oval | 17,60 s | 17,54 s | 0,77 cm |
| Segitiga | 15,28 s | 15,20 s | 1,18 cm |
| Chicane | 30,44 s | 30,42 s | 1,05 cm |

Waktu pada tabel adalah waktu simulasi. Simpangan terbesar dari posisi awal standar adalah 1,18 cm pada sirkuit segitiga. Nilai itu masih di bawah batas tepi pita 2,50 cm. Semua uji dengan posisi awal bergeser juga menyelesaikan satu putaran. Pada uji tersebut, simpangan maksimum 2,00 cm tercatat sejak posisi awal.

Keempat paket berhasil dibangun dan tujuh unit test pengendali lulus. Pada uji perubahan parameter, target 0,55 m/s ditolak, target 0,0 m/s menghasilkan perintah maju dan putar nol, dan target 0,50 m/s dapat diterapkan kembali. Odometri sempat membaca 0,515 m/s pada uji posisi awal bergeser. Batas 0,50 m/s diterapkan pada setelan dan perintah maju. Pembacaan odometri dipengaruhi oleh dinamika gerak dalam simulator.

## 7. Kesimpulan

Robot dengan tujuh sensor IR virtual berhasil menyelesaikan dua putaran berturut-turut pada oval, segitiga, dan chicane dengan target 0,50 m/s. Pusat robot berada dalam lebar pita pada skenario yang diuji. Pengaturan target kecepatan saat simulasi berjalan juga berfungsi. Hasil ini berlaku untuk model, lintasan, dan kondisi pengujian di Gazebo.

## 8. Referensi dan video demonstrasi

- [Dokumentasi ROS 2 Humble](https://docs.ros.org/en/humble/)
- [ROS Index · gazebo_ros_pkgs untuk Humble](https://index.ros.org/p/gazebo_ros_pkgs/)
- [Dokumentasi teknis dan metode pengujian proyek](docs/04-pengujian.md)

**Video demonstrasi** · Tautan belum tersedia.
