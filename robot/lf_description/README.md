# LF description — model robot (Anggota 1)

Acuan sementara: ROS 2 Jazzy + Gazebo Harmonic (Ubuntu 24.04 atau container yang sesuai). Belum diuji runtime; sesuaikan dengan environment resmi kelompok sebelum merge.

## Spesifikasi revisi PCB-style (meter, kg)
- Bentuk terinspirasi foto robot LF: PCB belakang melintang, lengan sempit ke depan, dan bar sensor berbentuk busur.
- PCB belakang 0.104 × 0.146 m, ketebalan 0.003 m; panjang total sekitar 0.26 m, lebar busur sekitar 0.28 m.
- Dua roda belakang, radius 0.028 m, lebar 0.022 m, jarak antarpusat 0.17 m.
- Massa badan dan komponen elektronik diperkirakan 0.45 kg; roda 0.055 kg per roda.
- Penyangga bola kecil di depan untuk stabilitas. Inertia, collision, dan friction masih berupa estimasi.
- Baterai, OLED, motor dan 13 chip sensor pada busur adalah detail visual; belum ada sensor garis aktif.
- +X maju, +Y kiri, +Z atas. Antarmuka kamera untuk anggota 2 tetap di (0.085, 0, 0.045) m relatif base_link, pitch +0.70 rad; posisi harus disepakati.
- Dimensi adalah rancangan simulasi, bukan hasil pengukuran foto.

## Build dan uji (terminal Linux/ROS 2, dari root repository)

```bash
source /opt/ros/jazzy/setup.bash
sudo apt install ros-jazzy-ros-gz ros-jazzy-robot-state-publisher python3-colcon-common-extensions
colcon build --base-paths robot --symlink-install --packages-select lf_description
source install/setup.bash
ros2 launch lf_description sim.launch.py
```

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

World hanya bidang uji kosong, bukan line map tugas. Belum ada algoritma line following atau tuning final.

Referensi: https://gazebosim.org/docs/harmonic/moving_robot/ dan https://gazebosim.org/docs/harmonic/ros2_interop/
