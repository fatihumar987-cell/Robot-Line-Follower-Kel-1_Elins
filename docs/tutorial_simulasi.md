# Tutorial pemasangan dan integrasi Robot LF V3
Kelompok 1 Elektronika dan Instrumentasi UGM | ROS 2 Humble + Gazebo Classic 11.10.2

## 1. Persiapan
- Windows: Docker Desktop, VcXsrv/XLaunch, akun GitHub yang sudah menerima akses repo private.
- Linux di container: ROS 2 Humble, Gazebo Classic 11, gazebo_ros, gazebo_plugins, robot_state_publisher, colcon, teleop_twist_keyboard.
- Environment yang dipakai pada pengujian: image lokal docker-ros2_sim, container line_follower_sim. Dockerfile image asli tidak tersedia dalam repo; anggota yang belum punya environment harus meminta environment asli dari kelompok atau menyiapkan lingkungan Humble/Gazebo Classic yang setara. Jangan gunakan plugin Harmonic.
- Model V3 telah berhasil ditampilkan dengan warna dan pengguna melaporkan kontrol keyboard berjalan. Integrasi kamera dan lintasan belum diuji.

## 2. Ambil repository
Di Windows, login GitHub dan clone repo, atau buka Code > Download ZIP pada branch main, ekstrak ke Downloads. Contoh PowerShell jika Git telah terinstal:
```powershell
cd "$env:USERPROFILE\Downloads"
git clone https://github.com/fatihumar987-cell/Robot-Line-Follower-Kel-1_Elins.git
```
Jika memakai ZIP, pastikan menemukan direktori yang benar-benar berisi robot/lf_description dan maps. Jangan menyalin file dari versi lama. Untuk menemukan package (PowerShell):
```powershell
Get-ChildItem "$env:USERPROFILE\Downloads" -Directory
```
Untuk perintah di bawah, contoh root repo hasil clone:
```powershell
$repo = "$env:USERPROFILE\Downloads\Robot-Line-Follower-Kel-1_Elins"
Test-Path "$repo\robot\lf_description\package.xml"
```
Jika False, sesuaikan $repo dengan folder ekstraksi yang sebenarnya. Jangan masukkan prompt PS ke perintah.

## 3. Siapkan dan build di Docker
Jalankan perintah PowerShell berikut. Jika container sudah Running, docker start tidak diperlukan.
```powershell
docker ps -a
docker start line_follower_sim
docker exec line_follower_sim mkdir -p /root/lf_test_ws/src
docker cp "$repo\robot\lf_description" line_follower_sim:/root/lf_test_ws/src/
docker cp "$repo\maps" line_follower_sim:/root/lf_test_ws/
docker exec -it line_follower_sim bash
```
Di dalam Docker (prompt root@...), jalankan:
```bash
cd /root/lf_test_ws
source /opt/ros/humble/setup.bash
echo $ROS_DISTRO
gazebo --version
colcon build --symlink-install --packages-select lf_description
source install/setup.bash
ls install/lf_description/share/lf_description/meshes
```
Harus ada chassis.dae dan wheel.dae, dan build selesai 1 package. Symlink normal. Tidak mengubah /ros2_ws/src/line_follower_bot.

## 4. GUI Windows dan server
XLaunch: Multiple windows, display 0, Start no client, Native OpenGL tidak dicentang; aktifkan TCP listener (-listen tcp). Jika akses X11 ditolak, pada jaringan privat tepercaya saja gunakan Disable access control sementara; batasi firewall ke jaringan/host Docker yang diperlukan, jangan expose port 6000 ke publik, dan tutup VcXsrv setelah selesai. Jangan buka dua instance pada display 0.
```powershell
Get-Process vcxsrv -ErrorAction SilentlyContinue
Test-NetConnection localhost -Port 6000
```
Di terminal Docker dari tahap 3, jalankan server:
```bash
export GAZEBO_MODEL_PATH=/root/lf_test_ws/install/lf_description/share:$GAZEBO_MODEL_PATH
ros2 launch lf_description sim.launch.py gui:=false
```
Tunggu Successfully spawned entity [line_follower]. Biarkan server aktif.
Buka PowerShell baru untuk GUI (perintah dapat disalin sekaligus; backtick adalah lanjutan baris PowerShell):
```powershell
docker exec line_follower_sim bash -lc "mkdir -p /tmp/runtime-root && chmod 700 /tmp/runtime-root"
docker exec -it `
  -e DISPLAY=host.docker.internal:0.0 `
  -e LIBGL_ALWAYS_SOFTWARE=1 `
  -e QT_X11_NO_MITSHM=1 `
  -e XDG_RUNTIME_DIR=/tmp/runtime-root `
  -e GAZEBO_MODEL_PATH=/root/lf_test_ws/install/lf_description/share `
  line_follower_sim bash -lc "source /opt/ros/humble/setup.bash && source /root/lf_test_ws/install/setup.bash && gzclient --verbose"
```
Model harus berwarna hitam, silver, dan oranye. Warning Missing model.config untuk folder share bukan otomatis kegagalan mesh. Jika hanya bola muncul, cek path mesh di server DAN GUI.

## 5. Uji kendali
PowerShell baru:
```powershell
docker exec -it line_follower_sim bash -lc "source /opt/ros/humble/setup.bash && ros2 run teleop_twist_keyboard teleop_twist_keyboard"
```
Tekan i maju, koma mundur, j putar kiri, l putar kanan, k atau spasi berhenti, q/z tambah/kurangi kecepatan; fokus terminal, bukan Gazebo. Ctrl+C untuk keluar. Jangan jalankan teleop dan controller otomatis bersamaan.
Untuk pemeriksaan (terminal Docker lain, source Humble):
```bash
ros2 topic info /cmd_vel
ros2 topic echo /odom --once
ros2 topic echo /joint_states --once
```
Jika perlu, hentikan teleop lalu kirim nol: `ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'`.

## 6. Integrasi line map (panduan, belum diuji)
Simpan world kelompok sebagai maps/track.world atau maps/track.sdf, dan model/tekstur di maps/models/ dengan struktur masing-masing model.config dan model.sdf. Lintasan final belum tersedia; jangan menganggap world uji kosong sebagai lintasan final. Pastikan world SDF kompatibel Gazebo Classic (mis. SDF 1.6), punya ground collision dan cahaya, garis terlihat jelas pada permukaan, serta aset dapat di-resolve. Gunakan meter, +X maju, +Y kiri, +Z atas. Hindari robot duplikat dalam world.
Setelah file map siap, salin ulang maps dari Windows menggunakan docker cp (lihat tahap 3).
Hentikan launch lama dengan Ctrl+C; bila gzserver masih hidup setelah keluar, restart container hanya jika memang tidak ada simulasi lain yang perlu dipertahankan. Buka bash lagi, source ROS dan workspace:
```bash
source /opt/ros/humble/setup.bash
source /root/lf_test_ws/install/setup.bash
export GAZEBO_MODEL_PATH=/root/lf_test_ws/install/lf_description/share:/root/lf_test_ws/maps/models:$GAZEBO_MODEL_PATH
ros2 launch lf_description map.launch.py gui:=false \
  world:=/root/lf_test_ws/maps/track.world \
  x:=0.0 y:=0.0 z:=0.01 yaw:=0.0
```
map.launch.py adalah launch opsional baru; belum diuji pada perangkat. Ubah world dan pose sesuai lintasan, x/y/z dalam meter, yaw radian. Default z 0.01 adalah offset model terhadap lantai, bukan tinggi chassis; sesuaikan bila permukaan map berbeda. Untuk GUI tambahkan juga /root/lf_test_ws/maps/models pada GAZEBO_MODEL_PATH (pisahkan dengan titik dua). Uji spawn, pose awal, gerak manual dan collision sebelum mengaktifkan kontrol otomatis.

## 7. Kontrak integrasi antaranggota
- Robot: /cmd_vel (geometry_msgs/msg/Twist; linear.x m/s, angular.z rad/s), /odom (nav_msgs/msg/Odometry), /joint_states, /tf, /clock. wheel radius 0.028 m, separation 0.17 m.
- Kamera: frame camera_link sementara di (0.085, 0, 0.045) m relatif base_link, pitch +0.70 rad; belum sensor aktif. Anggota kamera menentukan sensor, optical frame, topik dan kalibrasi bersama anggota kontrol. Modul sensor visual pada mesh bukan sensor simulasi. Perlu cek oklusi cover/garis.
- Controller: subscribe topik kamera yang disepakati, publish /cmd_vel; gunakan waktu simulasi jika diperlukan. Simpan parameter di config/; jangan klaim tuning sebelum diuji.
- Map: catat nama world, lokasi start (x,y,yaw), ukuran garis dan aset; tes tampilan melalui kamera setelah sensor tersedia.
- Hanya satu publisher penggerak aktif saat tes. Simpan bukti uji dan hasil nyata di docs/laporan.md; video menyusul.

## 8. Troubleshooting
| Gejala | Tindakan |
| --- | --- |
| Entity already exists / exit 255 | Hentikan launch lama, cek docker exec line_follower_sim pgrep -a -x gzserver; bila perlu docker restart line_follower_sim, lalu jalankan satu server. |
| Can't open display / GLX BadDrawable | Cek VcXsrv dan port 6000; restart satu instance XLaunch dengan Native OpenGL off, cek DISPLAY dan software rendering. |
| Hanya bola terlihat | Pastikan mesh .dae ada di share; GAZEBO_MODEL_PATH pada server dan GUI; lihat log mesh. |
| Runtime dir error | Buat /tmp/runtime-root dan chmod 700, set XDG_RUNTIME_DIR. |
| Robot tidak bergerak | Pastikan simulasi tidak pause, terminal teleop fokus, cek /cmd_vel dan /odom, hentikan publisher lain. |
| ALSA warning | Biasanya tidak fatal bila spawn berhasil. |

## 9. Kolaborasi
Setiap anggota membuat branch sendiri, commit pekerjaan nyata, push dan pull request ke main; jangan mengklaim commit otomatis sebagai kontribusi pribadi. Jangan push token, image Docker besar, atau folder build/install/log. Model robot teruji secara visual dan kontrol manual menurut laporan pengguna; map, kamera, kontrol otomatis, dan launch integrasi belum tervalidasi.
