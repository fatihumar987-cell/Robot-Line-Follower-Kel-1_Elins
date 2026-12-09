# Anggota 1 · Model robot

Paket `lf_description` memuat URDF, mesh sasis dan roda, serta peluncur uji model. Robot memiliki dua roda penggerak berdiameter 56 mm dengan jarak antarpusat 170 mm. Caster depan menopang badan. Plugin differential drive menerima `/cmd_vel` dan menerbitkan posisi melalui `/odom`.

Tujuh sensor IR terpasang di bawah sasis. Garis sensor berada 180 mm di depan poros roda dan setiap sensor berjarak 20 mm. Sumbu pancaran tiap sensor mengarah ke lantai. Parameter pantulan dan tata letak arena dijelaskan pada pekerjaan anggota 2.

## Uji robot dengan perintah manual

Setelah build dan source workspace, jalankan `ros2 launch lf_description sim.launch.py` di salah satu terminal. Gunakan terminal lain untuk mengirim perintah gerak berikut.

```bash
ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.10}, angular: {z: 0.3}}'
```

Tekan Ctrl+C pada pengirim, lalu jalankan `ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist '{}'` untuk berhenti. Peluncur model ini memakai arena uji kosong. Uji mengikuti garis menggunakan `lf_bringup`.

[Lihat kode dan aset](../src/lf_description/urdf/line_follower.urdf) · [Kembali ke laporan](../LAPORAN.md)
