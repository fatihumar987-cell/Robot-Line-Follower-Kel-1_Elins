"""Measure line-following on a selected circuit from Gazebo odometry."""

import argparse
import csv
from math import hypot
from pathlib import Path
from time import monotonic

import rclpy
from ament_index_python.packages import get_package_share_directory
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data


class Track:
    def __init__(self, path):
        with path.open(newline='') as stream:
            points = [(float(row['x_m']), float(row['y_m'])) for row in csv.DictReader(stream)]
        self.segments = []
        self.length = 0.0
        for (x, y), (nx, ny) in zip(points, points[1:] + points[:1]):
            dx, dy = nx - x, ny - y
            length = hypot(dx, dy)
            self.segments.append((x, y, dx, dy, length, self.length))
            self.length += length

    def project(self, x, y):
        """Return distance along the track and lateral distance to its centerline."""
        best_squared = float('inf')
        closest = 0.0
        for ax, ay, dx, dy, length, start in self.segments:
            tx, ty = x - ax, y - ay
            fraction = max(0.0, min(1.0, (tx * dx + ty * dy) / (length * length)))
            distance_squared = (tx - fraction * dx) ** 2 + (ty - fraction * dy) ** 2
            if distance_squared < best_squared:
                best_squared = distance_squared
                closest = start + fraction * length
        return closest, best_squared ** 0.5


class LapMonitor(Node):
    def __init__(self, track, lap_count):
        super().__init__('uji_putaran')
        self.track = track
        self.lap_count = lap_count
        self.completed = 0
        self.previous_s = None
        self.lap_start = None
        self.progress = 0.0
        self.max_error = 0.0
        self.max_speed = 0.0
        self.create_subscription(Odometry, '/odom', self.measure, qos_profile_sensor_data)

    def measure(self, message):
        pos = message.pose.pose.position
        stamp = message.header.stamp
        now = stamp.sec + stamp.nanosec * 1e-9
        distance, error = self.track.project(pos.x, pos.y)
        if self.previous_s is None:
            self.previous_s = distance
            self.lap_start = now
            print(f'Panjang sirkuit: {self.track.length:.2f} m. Putaran dihitung dari posisi awal monitor.',
                  flush=True)
        self.max_error = max(self.max_error, error)
        self.max_speed = max(self.max_speed, hypot(message.twist.twist.linear.x,
                                                   message.twist.twist.linear.y))
        length = self.track.length
        change = distance - self.previous_s
        self.progress += (change + length / 2.0) % length - length / 2.0
        self.previous_s = distance
        if self.progress >= length:
            self.completed += 1
            print(f'Putaran {self.completed}: {now-self.lap_start:.2f} s simulasi | '
                  f'simpangan maks {self.max_error * 100:.2f} cm | '
                  f'kecepatan odom maks {self.max_speed:.3f} m/s', flush=True)
            self.progress -= length
            self.lap_start = now
            self.max_error = self.max_speed = 0.0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--track', choices=('oval', 'segitiga', 'chicane'), default='oval')
    parser.add_argument('--laps', type=int, default=1)
    parser.add_argument('--timeout', type=float, default=180)
    args = parser.parse_args()
    if args.laps < 1 or args.timeout <= 0.0:
        parser.error('laps dan timeout harus positif')
    rclpy.init()
    share = Path(get_package_share_directory('lf_world'))
    monitor = LapMonitor(Track(share / 'track_data' / f'{args.track}.csv'), args.laps)
    deadline = monotonic() + args.timeout
    try:
        while rclpy.ok() and monitor.completed < monitor.lap_count and monotonic() < deadline:
            rclpy.spin_once(monitor, timeout_sec=0.2)
        if monitor.completed < monitor.lap_count:
            raise SystemExit(f'Putaran selesai {monitor.completed}/{monitor.lap_count}. '
                             f'Kemajuan putaran aktif {monitor.progress:.2f} m.')
    finally:
        monitor.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
