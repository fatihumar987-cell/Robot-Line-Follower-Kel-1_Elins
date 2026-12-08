# Laporan Proyek Robot Line Follower IR

**Kelompok 1 · Elektronika dan Instrumentasi UGM**

## 1. Latar belakang dan tujuan

Robot *line follower* perlu mengoreksi arah secara terus-menerus ketika melintasi garis lurus dan tikungan. Proyek ini menguji kemampuan robot mempertahankan posisi di atas pita hitam dengan menggunakan sensor pantulan IR virtual. Robot disimulasikan di Gazebo Classic 11.10.2 dan dikendalikan melalui ROS 2 Humble. Target kecepatan dapat diubah selama simulasi dalam rentang 0,0–0,50 m/s.

## 2. Perancangan sistem

| Bagian | Penerapan | Dokumentasi |
|---|---|---|
| Model robot | Dua roda penggerak berdiameter 56 mm, jarak antarroda 170 mm, dan caster depan | [01 · Model robot](docs/01-model.md) |
| Lintasan dan sensor | Tiga sirkuit tertutup dengan pita 5 cm serta tujuh sensor IR yang dipasang 18 cm di depan poros roda | [02 · Lintasan dan sensor](docs/02-lintasan-sensor.md) |
| Pengendali | Posisi garis diperkirakan dari rata-rata berbobot pembacaan sensor. Kecepatan dikurangi ketika perlu membelok lebih tajam | [03 · Program kontrol](docs/03-kontrol.md) |
| Integrasi dan uji | Peluncur memilih world, memunculkan robot, dan menjalankan pengendali. Monitor putaran mengukur posisi dari odometri | [04 · Pengujian](docs/04-pengujian.md) |

![Peta tiga sirkuit dan arah awal robot](docs/images/peta-sirkuit.png)

```mermaid
flowchart LR
    A["Pantulan 7 sensor IR"] --> B["Perkiraan posisi garis"]
    B --> C["Pengendali ROS 2"]
    C --> D["Perintah /cmd_vel"]
    D --> E["Penggerak roda"]
```

## 3. Metode pengujian

Robot dijalankan dari posisi awal standar dengan target 0,50 m/s. Setiap sirkuit diuji selama dua putaran berturut-turut. Monitor membaca `/odom` dan menghitung simpangan pusat robot terhadap garis tengah. Dengan pita selebar 5 cm, pusat robot dinilai berada di dalam pita apabila simpangannya tidak melebihi 2,50 cm. Uji tambahan dilakukan satu putaran per sirkuit dari posisi awal bergeser 2 cm dan arah awal 0,08 rad menuju garis.

## 4. Hasil dan pembahasan

| Sirkuit | Putaran 1 | Putaran 2 | Simpangan maksimum |
|---|---:|---:|---:|
| Oval | 17,60 s | 17,54 s | 0,77 cm |
| Segitiga | 15,28 s | 15,20 s | 1,18 cm |
| Chicane | 30,44 s | 30,42 s | 1,05 cm |

Seluruh waktu di atas menggunakan jam simulasi. Simpangan terbesar dari posisi awal standar adalah 1,18 cm pada segitiga. Ketiga uji dengan posisi awal bergeser juga selesai, dengan simpangan maksimum 2,00 cm yang tercatat sejak posisi awal. Empat paket ROS 2 berhasil dibangun dan tujuh pengujian unit pengendali lulus.

Target 0,55 m/s ditolak saat simulasi berjalan. Target 0,0 m/s menghasilkan perintah gerak nol dan target 0,50 m/s dapat diterapkan kembali. Batas 0,50 m/s berlaku pada setelan dan perintah maju. Odometri sempat membaca 0,515 m/s pada uji posisi awal bergeser karena dinamika roda simulasi.

## 5. Kesimpulan

Pada kondisi pengujian, robot dapat menyelesaikan dua putaran di masing-masing sirkuit dengan pusat robot tetap berada dalam lebar pita. Perlambatan saat membelok menjaga koreksi arah ketika kelengkungan lintasan meningkat. Hasil ini mengukur kinerja robot dan sensor virtual di Gazebo. Akurasi sensor IR fisik memerlukan pengujian tersendiri.

[Petunjuk menjalankan proyek](README.md) · [Rincian pengujian](docs/04-pengujian.md)
