# LF description — model robot (Anggota 1)

Target: ROS 2 Humble + Gazebo Classic 11.10.2, sesuai container line_follower_sim. Model V3 berhasil tampil di Gazebo dan kontrol keyboard dilaporkan berjalan oleh pengguna pada 6 Desember 2026. Tidak memerlukan ros_gz_bridge untuk plugin Classic.

## Spesifikasi revisi PCB-style (meter, kg)
- Bentuk terinspirasi foto robot LF: PCB belakang melintang, lengan sempit ke depan, dan bar sensor berbentuk busur.
- PCB belakang 0.104 × 0.146 m, ketebalan 0.003 m; panjang total sekitar 0.26 m, lebar busur sekitar 0.28 m.
- Dua roda belakang, radius 0.028 m, lebar 0.022 m, jarak antarpusat 0.17 m.
- Massa badan dan komponen elektronik diperkirakan 0.45 kg; roda 0.055 kg per roda.
- Penyangga bola kecil di depan untuk stabilitas. Inertia, collision, dan friction masih berupa estimasi.
- Baterai, elektronik dan 9 modul sensor pada busur V3 adalah detail visual; belum ada sensor garis aktif.
- +X maju, +Y kiri, +Z atas. Antarmuka kamera untuk anggota 2 tetap di (0.085, 0, 0.045) m relatif base_link, pitch +0.70 rad; posisi harus disepakati.
- Dimensi adalah rancangan simulasi, bukan hasil pengukuran foto.

## Revisi visual industrial
Mesh COLLADA berwarna (hitam, silver, oranye) dengan busur kontinu, detail roda, cover elektronik, baterai, baut, dan indikator. Material tertanam pada mesh agar tidak bergantung pada warna URDF yang sering diabaikan Gazebo Classic. Detail hanya visual; sensor garis belum aktif. Jarak roda 0.17 m, diameter 0.056 m, joint, topik dan parameter penggerak tetap. Collision disederhanakan, termasuk deck dan busur; massa/inertia tetap estimasi dan perlu uji ulang. Bentuk ini merupakan pendekatan simulasi, bukan CAD siap produksi.

Panduan lengkap Windows/Docker dan integrasi map: [docs/tutorial_simulasi.md](../../docs/tutorial_simulasi.md).

## Build dan uji (terminal Linux/ROS 2, dari root repository)

```bash
source /opt/ros/humble/setup.bash
# Jika dependensi belum tersedia, install ros-humble-gazebo-ros-pkgs dan robot-state-publisher.
colcon build --base-paths robot --symlink-install --packages-select lf_description
source install/setup.bash
ros2 launch lf_description sim.launch.py
```

Untuk Docker tanpa GUI, jalankan `ros2 launch lf_description sim.launch.py gui:=false`.

Terminal kedua, dari root repo, source ROS dan install/setup.bash, lalu:

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.15}, angular: {z: 0.0}}'
```

Hentikan publisher dengan Ctrl+C, kemudian kirim nol:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'
```

Uji belok dengan linear.x=0.0 dan angular.z=0.6, lalu kirim nol kembali.
Periksa `ros2 topic echo /odom --once`, `ros2 topic echo /joint_states --once` dan `ros2 run tf2_ros tf2_echo odom base_footprint` (jika tf2_ros tersedia).

## Kriteria uji
- Robot muncul stabil di permukaan tanpa jatuh.
- Perintah maju menghasilkan perpindahan pada odom.
- Perintah belok menghasilkan perubahan yaw; roda bergerak berbeda arah.
- Kedua joint state tersedia dan TF terhubung.
- Perintah nol menghentikan robot.

World hanya bidang uji kosong, bukan line map tugas. Launch opsional `map.launch.py` menerima argumen `world`, `x`, `y`, `z`, `yaw`, dan `gui`; belum diuji pada perangkat. Belum ada algoritma line following atau tuning final.

Referensi: https://github.com/ros-simulation/gazebo_ros_pkgs/wiki/ROS-2-Migration:-Diff-drive

Catatan: config/bridge.yaml merupakan arsip konfigurasi Harmonic sebelumnya, tidak digunakan oleh launch Classic.

## Camera extension (experimental)
See [camera description](../../docs/camera_description.md). This branch adds a virtual RGB sensor and test stripe world; camera runtime validation is pending. Earlier camera placeholder coordinates in the historical specification are superseded by the camera description.
