"""Estimate line position from seven IR reflectance readings."""

from math import isfinite, sqrt

SENSOR_POSITIONS = (0.060, 0.040, 0.020, 0.0, -0.020, -0.040, -0.060)
DARK_REFLECTANCE = 10.0
FLOOR_REFLECTANCE = 100.0
MAX_SPEED = 0.50
LOOKAHEAD = 0.18
MAX_TURN_RATE = 2.2
MAX_LATERAL_ACCEL = 0.22
TURN_SLOWDOWN_START = 0.012
TURN_SLOWDOWN_FULL = 0.045


def line_offset(reflectance):
    """Return the weighted line position (m, positive to the left) or None."""
    if len(reflectance) != len(SENSOR_POSITIONS) or not all(map(isfinite, reflectance)):
        return None
    contrast = FLOOR_REFLECTANCE - DARK_REFLECTANCE
    darkness = [max(0.0, min(1.0, (FLOOR_REFLECTANCE - value) / contrast))
                for value in reflectance]
    weight = sum(darkness)
    # One ray out of five on a sensor counts as 0.20.
    if weight < 0.18 or weight >= len(SENSOR_POSITIONS) - 0.5:
        return None
    return sum(y * strength for y, strength in zip(SENSOR_POSITIONS, darkness)) / weight


def velocity(offset, forward_speed):
    """Return linear and angular velocity commands from the IR estimate."""
    if offset is None:
        return 0.0, 0.0
    # Reduce travel speed and tighten the turn as the line approaches the edge.
    turn = min(1.0, max(0.0, (abs(offset) - TURN_SLOWDOWN_START) /
                        (TURN_SLOWDOWN_FULL - TURN_SLOWDOWN_START)))
    linear = forward_speed * (1.0 - 0.60 * turn)
    gain = 2.6 + 2.2 * turn
    curvature = gain * offset / (LOOKAHEAD * LOOKAHEAD + offset * offset)
    if curvature:
        linear = min(linear, sqrt(MAX_LATERAL_ACCEL / abs(curvature)))
    angular = max(-MAX_TURN_RATE, min(MAX_TURN_RATE, linear * curvature))
    return linear, angular
