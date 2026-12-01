"""
Shared hardware setup for the Raspberry Pi robot car projects.

Every project in this folder imports its motors and sensors from here, so the
wiring only has to be changed in one place.  Pin numbers are BCM (GPIO) numbers,
not physical header pin numbers.
"""
from gpiozero import AngularServo, DistanceSensor, LineSensor, Motor, Robot

# ---------- L298N motor driver ----------
IN1, IN2, ENA = 17, 27, 12    # left motors  (ENA on hardware-PWM pin GPIO12)
IN3, IN4, ENB = 22, 23, 13    # right motors (ENB on hardware-PWM pin GPIO13)

# ---------- Sensors ----------
TRIG, ECHO = 24, 25           # HC-SR04 (ECHO through a 1k / 2k voltage divider!)
SERVO = 18                    # SG90 signal
IR_LEFT, IR_RIGHT = 5, 6      # IR line / obstacle modules (power them from 3.3 V)


def make_robot():
    """Four-wheel robot: front + rear motors on each side are wired in parallel."""
    return Robot(
        left=Motor(forward=IN1, backward=IN2, enable=ENA),
        right=Motor(forward=IN3, backward=IN4, enable=ENB),
    )


def make_distance_sensor():
    """HC-SR04 ultrasonic sensor. .distance is in metres (max 2 m)."""
    return DistanceSensor(echo=ECHO, trigger=TRIG, max_distance=2.0)


def make_servo():
    """SG90 servo: 0 = straight ahead, positive = left, negative = right."""
    return AngularServo(SERVO, min_angle=-90, max_angle=90,
                        min_pulse_width=0.0005, max_pulse_width=0.0024)


def make_line_sensors():
    """Two IR modules. is_active is True when the sensor sees the black line."""
    return LineSensor(IR_LEFT, partial=True), LineSensor(IR_RIGHT, partial=True)


def cm(sensor):
    """Distance from an HC-SR04 in centimetres."""
    return sensor.distance * 100
