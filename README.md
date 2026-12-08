# Line Follower IR V3

Paket ROS 2 Humble dan Gazebo Classic 11 berisi empat paket dan tiga sirkuit tertutup. Tujuh sensor IR virtual membaca intensitas pantulan dan mengarahkan robot. Kecepatan maju target dapat diatur dari 0,0 sampai 0,5 m/s.

![Tiga sirkuit dan posisi start](docs/images/peta-sirkuit.png)

| Pilihan `track` | Bentuk lintasan | Panjang |
|---|---|---:|
| `oval` | Dua ruas lurus panjang dan tikungan lebar | 7,61 m |
| `segitiga` | Tiga tikungan membulat dengan radius berbeda | 6,10 m |
| `chicane` | Rangkaian belok kiri–kanan dan ruas lurus panjang | 13,62 m |

## Siapkan Ubuntu

Gunakan Ubuntu 22.04, ROS 2 Humble, dan Gazebo Classic 11. Di Windows, buka Ubuntu 22.04 pada WSL 2 dengan WSLg untuk melihat jendela Gazebo. Sesudah sumber paket ROS 2 ditambahkan, jalankan:

```bash
sudo apt update
sudo apt install ros-humble-ros-base gazebo ros-humble-gazebo-ros-pkgs \
  ros-humble-robot-state-publisher ros-humble-ament-cmake \
  python3-colcon-common-extensions build-essential cmake unzip
```

- [Instalasi WSL](https://learn.microsoft.com/windows/wsl/install)
- [Instalasi ROS 2 Humble di Ubuntu](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)

## Build dan jalankan

Buka terminal Ubuntu di root repositori. Pada contoh ini folder proyek berada di home Ubuntu.

```bash
cd ~/line-follower-ros2
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch lf_bringup simulation.launch.py track:=chicane speed:=0.5
```

Gunakan `track:=oval`, `track:=segitiga`, atau `track:=chicane`. Tekan Ctrl+C di terminal peluncur sebelum pindah sirkuit. Lintasan mulai dari posisi x = 0 dan y = 0 dengan arah +X. Tambahkan `gui:=false` untuk menjalankan simulator tanpa jendela. Setelan bawaan adalah `track:=oval` dan `speed:=0.25`.

## Ubah kecepatan sambil berjalan

Buka terminal Ubuntu kedua dan source ROS 2.

```bash
source /opt/ros/humble/setup.bash
ros2 param set /line_follower forward_speed 0.35
```

Gunakan nilai desimal `0.0` untuk berhenti atau `0.5` untuk kembali ke target maksimum. Robot memperlambat secara otomatis di tikungan dan saat garis mendekati sensor tepi. Batas 0,5 m/s berlaku untuk target dan perintah maju. Kecepatan yang terlihat pada odometri dapat berfluktuasi sedikit karena dinamika roda dan kontak simulasi.

## Pantau sensor dan catat putaran

Gunakan `ros2 topic echo /ir/reflectance --once` untuk membaca tujuh intensitas dari kiri ke kanan. Nilai yang mendekati 100 menunjukkan lantai terang. Nilai yang mendekati 10 menunjukkan garis. Saat kehilangan garis bertahan lebih dari 0,12 detik sejak deteksi terakhir, perintah maju dan putar menjadi nol.

Untuk mengukur dua putaran, siapkan terminal kedua dan jalankan monitor sebelum membuka simulasi dengan pilihan sirkuit yang sama.

```bash
cd ~/line-follower-ros2
source /opt/ros/humble/setup.bash
source install/setup.bash
python3 src/lf_bringup/uji_putaran.py --track chicane --laps 2
```

Hasil uji dan simpangan maksimum tercatat di [LAPORAN.md](LAPORAN.md).

## Dokumentasi

- [Laporan lengkap](LAPORAN.md)
- [Model robot](docs/01-model.md)
- [Lintasan dan sensor IR](docs/02-lintasan-sensor.md)
- [Program kontrol](docs/03-kontrol.md)
- [Metode dan hasil pengujian](docs/04-pengujian.md)
