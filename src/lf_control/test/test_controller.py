import math
import unittest

from lf_control.controller import MAX_LATERAL_ACCEL, MAX_SPEED, line_offset, velocity


class ControllerTest(unittest.TestCase):
    def test_center_left_and_right(self):
        for index in (0, 3, 6):
            readings = [100.0] * 7
            readings[index] = 10.0
            with self.subTest(index=index):
                offset = line_offset(readings)
                self.assertAlmostEqual(offset, (3 - index) * 0.020)
                _, angular = velocity(offset, 0.12)
                self.assertEqual(math.copysign(1, angular), -1 if index == 6 else 1)
        self.assertEqual(velocity(0.0, 0.12), (0.12, 0.0))

    def test_weighted_reading(self):
        self.assertAlmostEqual(line_offset([100, 100, 55, 10, 100, 100, 100]), 0.020 / 3)

    def test_one_ray_sees_edge(self):
        self.assertAlmostEqual(line_offset([82, 100, 100, 100, 100, 100, 100]), 0.060)

    def test_invalid_or_missing_line(self):
        cases = ([100] * 7, [10] * 7, [float('nan')] * 7, [10] * 6)
        for readings in cases:
            with self.subTest(readings=readings):
                self.assertIsNone(line_offset(readings))
                self.assertEqual(velocity(line_offset(readings), 0.12), (0.0, 0.0))

    def test_edge_correction_is_tighter_and_slower(self):
        near_linear, near_angular = velocity(0.02, 0.18)
        edge_linear, edge_angular = velocity(0.06, 0.18)
        self.assertLess(edge_linear, near_linear)
        self.assertGreater(edge_angular / edge_linear, near_angular / near_linear)
        self.assertAlmostEqual(edge_linear, 0.072)

    def test_maximum_speed_and_turn_limit(self):
        self.assertEqual(velocity(0.0, MAX_SPEED), (0.50, 0.0))
        for offset in (0.015, 0.025, 0.04):
            with self.subTest(offset=offset):
                linear, angular = velocity(offset, MAX_SPEED)
                self.assertLess(linear, MAX_SPEED)
                self.assertLessEqual(linear * abs(angular), MAX_LATERAL_ACCEL + 1e-9)

    def test_speed_change_stop_and_curve(self):
        self.assertEqual(velocity(0.015, 0.0), (0.0, 0.0))
        self.assertEqual(velocity(0.0, 0.08), (0.08, 0.0))
        self.assertEqual(velocity(0.0, 0.18), (0.18, 0.0))
        slow, slow_turn = velocity(0.03, 0.08)
        fast, fast_turn = velocity(0.03, 0.18)
        self.assertTrue(0 < slow < fast < 0.18)
        self.assertTrue(0 < slow_turn < fast_turn)


if __name__ == '__main__':
    unittest.main()
