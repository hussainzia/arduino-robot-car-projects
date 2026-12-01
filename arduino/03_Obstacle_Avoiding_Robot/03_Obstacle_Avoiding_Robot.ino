/*
  03 - Obstacle Avoiding Robot (Ultrasonic + Servo)
  -------------------------------------------------
  Drives forward until something is closer than OBSTACLE_DISTANCE.
  Then it stops, backs up a little, looks left and right with the servo
  and turns toward the side with more free space.
  If both sides are blocked, it turns around.

  Board : Arduino Uno
  Parts : L298N, HC-SR04, SG90 servo, 4 DC motors
  Library: Servo (built into the Arduino IDE)
*/

#include <Servo.h>

// ---------- Pins ----------
#define ECHO_PIN  9
#define TRIG_PIN  10
#define SERVO_PIN 8

#define IN1 2   // left motors direction
#define ENA 3   // left motors speed (PWM)
#define IN2 4   // left motors direction
#define ENB 5   // right motors speed (PWM)
#define IN3 6   // right motors direction
#define IN4 7   // right motors direction

// ---------- Settings ----------
#define OBSTACLE_DISTANCE 25   // cm - stop and look around when closer than this
#define BLOCKED_DISTANCE  20   // cm - a side counts as blocked when closer than this
#define FORWARD_SPEED    150
#define TURN_SPEED       170
#define BACKUP_TIME      300   // ms
#define TURN_TIME        400   // ms (about 90 degrees - tune for your robot)

#define SERVO_CENTER 90
#define SERVO_LEFT  160
#define SERVO_RIGHT  20

Servo scanServo;

long readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long duration = pulseIn(ECHO_PIN, HIGH, 30000UL);
  if (duration == 0) return 500;          // nothing in range = lots of space
  return duration / 58;
}

long lookAt(int angle) {
  scanServo.write(angle);
  delay(400);
  return readDistanceCm();
}

void drive(int left, int right) {           // -255..255, negative = backward
  digitalWrite(IN1, left >= 0 ? HIGH : LOW);
  digitalWrite(IN2, left >= 0 ? LOW : HIGH);
  analogWrite(ENA, constrain(abs(left), 0, 255));
  digitalWrite(IN3, right >= 0 ? HIGH : LOW);
  digitalWrite(IN4, right >= 0 ? LOW : HIGH);
  analogWrite(ENB, constrain(abs(right), 0, 255));
}

void stopMotors() {
  analogWrite(ENA, 0); analogWrite(ENB, 0);
  digitalWrite(IN1, LOW); digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW); digitalWrite(IN4, LOW);
}

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT); pinMode(ENB, OUTPUT);
  stopMotors();
  scanServo.attach(SERVO_PIN);
  scanServo.write(SERVO_CENTER);
  delay(1000);
}

void loop() {
  long front = readDistanceCm();
  Serial.print("Front: "); Serial.print(front); Serial.println(" cm");

  if (front > OBSTACLE_DISTANCE) {
    drive(FORWARD_SPEED, FORWARD_SPEED);
    delay(50);
    return;
  }

  // Obstacle ahead
  stopMotors();
  delay(150);
  drive(-FORWARD_SPEED, -FORWARD_SPEED);   // back up a little
  delay(BACKUP_TIME);
  stopMotors();

  long left  = lookAt(SERVO_LEFT);
  long right = lookAt(SERVO_RIGHT);
  scanServo.write(SERVO_CENTER);
  delay(300);

  Serial.print("Left: "); Serial.print(left);
  Serial.print(" cm  Right: "); Serial.print(right); Serial.println(" cm");

  if (left < BLOCKED_DISTANCE && right < BLOCKED_DISTANCE) {
    drive(TURN_SPEED, -TURN_SPEED);         // both blocked: turn around
    delay(TURN_TIME * 2);
  } else if (left > right) {
    drive(-TURN_SPEED, TURN_SPEED);         // more space on the left
    delay(TURN_TIME);
  } else {
    drive(TURN_SPEED, -TURN_SPEED);         // more space on the right
    delay(TURN_TIME);
  }
  stopMotors();
  delay(150);
}
