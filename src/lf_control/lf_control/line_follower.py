"""Subscribe to Gazebo reflectance sensors and drive the line follower."""

from functools import partial
from math import isfinite
from time import monotonic

import rclpy
from geometry_msgs.msg import Twist
from rcl_interfaces.msg import FloatingPointRange, ParameterDescriptor, SetParametersResult
from rclpy.clock import Clock, ClockType
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32MultiArray

from .controller import MAX_SPEED, SENSOR_POSITIONS, line_offset, velocity

SENSOR_TIMEOUT = 0.30
LINE_LOSS_GRACE = 0.12
CONTROL_PERIOD = 0.025
DEFAULT_SPEED = 0.25


class LineFollower(Node):
    def __init__(self):
        super().__init__('line_follower')
        self.add_on_set_parameters_callback(self.validate_speed)
        self.declare_parameter(
            'forward_speed', DEFAULT_SPEED,
            ParameterDescriptor(
                description='Kecepatan maju target saat lurus, dalam m/s.',
                floating_point_range=[
                    FloatingPointRange(from_value=0.0, to_value=MAX_SPEED, step=0.0)]))
        # Check launch-time overrides as well as changes made during the run.
        result = self.validate_speed([self.get_parameter('forward_speed')])
        if not result.successful:
            raise ValueError(result.reason)

        self.samples = [None] * len(SENSOR_POSITIONS)
        self.status = None
        self.last_line = None
        for index in range(len(SENSOR_POSITIONS)):
            self.create_subscription(LaserScan, f'/ir/ir_{index + 1}',
                                     partial(self.on_scan, index), qos_profile_sensor_data)
        self.command = self.create_publisher(Twist, '/cmd_vel', 1)
        self.reflectance = self.create_publisher(Float32MultiArray, '/ir/reflectance', 1)
        self.steady_clock = Clock(clock_type=ClockType.STEADY_TIME)
        self.create_timer(CONTROL_PERIOD, self.send_command, clock=self.steady_clock)

    @staticmethod
    def validate_speed(parameters):
        for parameter in parameters:
            if parameter.name == 'forward_speed':
                value = parameter.value
                if not isinstance(value, float) or not isfinite(value) or not 0.0 <= value <= MAX_SPEED:
                    return SetParametersResult(
                        successful=False, reason=f'Gunakan angka desimal 0.0–{MAX_SPEED} m/s.')
        return SetParametersResult(successful=True)

    def on_scan(self, index, scan):
        if not scan.ranges or len(scan.ranges) != len(scan.intensities):
            return
        # An occasional missed ray should not erase an entire sensor sample.
        valid = [level for distance, level in zip(scan.ranges, scan.intensities)
                 if scan.range_min <= distance <= scan.range_max and isfinite(level)]
        if len(valid) * 2 > len(scan.ranges):
            self.samples[index] = (monotonic(), sum(valid) / len(valid))

    def send_command(self):
        now = monotonic()
        speed = self.get_parameter('forward_speed').value
        offset = None
        status = 'menunggu sensor IR atau data kedaluwarsa'
        if all(sample is not None and now - sample[0] < SENSOR_TIMEOUT for sample in self.samples):
            readings = [sample[1] for sample in self.samples]
            self.reflectance.publish(Float32MultiArray(data=readings))
            offset = line_offset(readings)
            status = 'garis hilang di bawah sensor IR'
            if offset is not None:
                self.last_line = (now, offset)
                status = 'garis terdeteksi'
            elif (self.last_line is not None and speed > 0.0
                  and now - self.last_line[0] < LINE_LOSS_GRACE):
                offset = self.last_line[1]
                speed *= 0.45
                status = 'mencari kembali garis dengan koreksi terakhir'
        else:
            self.last_line = None

        if speed == 0.0:
            self.last_line = None
        linear, angular = velocity(offset, speed)
        message = Twist()
        message.linear.x = linear
        message.angular.z = angular
        self.command.publish(message)
        if status != self.status:
            self.get_logger().info(status)
            self.status = status


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = None
    try:
        node = LineFollower()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            if rclpy.ok():
                node.command.publish(Twist())
            node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
