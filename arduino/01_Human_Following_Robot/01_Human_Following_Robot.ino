/*
  01 - Human Following Robot (Ultrasonic + Servo)
  -----------------------------------------------
  - Person straight ahead, 10-40 cm away  -> drive forward
  - Person closer than 10 cm              -> stop
  - Nothing ahead -> stop, the servo looks left and right,
                     and the robot turns toward the side where the person is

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
#define STOP_DISTANCE   10   // cm
#define FOLLOW_DISTANCE 40   // cm
#define FORWARD_SPEED  150   // 0-255
#define TURN_SPEED     170   // 0-255
#define TURN_TIME      200   // ms per turn step

#define SERVO_CENTER 90
#define SERVO_LEFT  150      // swap LEFT/RIGHT values if the servo looks the wrong way
#define SERVO_RIGHT  30

Servo scanServo;

// ---------- Ultrasonic ----------
long readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long duration = pulseIn(ECHO_PIN, HIGH, 30000UL);  // 0 if nothing in range
  return duration / 58;
}

long lookAt(int angle) {
  scanServo.write(angle);
  delay(350);
  return readDistanceCm();
}

bool personInRange(long d) {
  return d > 0 && d <= FOLLOW_DISTANCE;
}

// ---------- Motors ----------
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

// ---------- Setup ----------
void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT); pinMode(ENB, OUTPUT);
  stopMotors();

  scanServo.attach(SERVO_PIN);
  for (int pos = SERVO_CENTER; pos <= 180; pos++) { scanServo.write(pos); delay(10); }
  for (int pos = 180; pos >= 0; pos--)            { scanServo.write(pos); delay(10); }
  for (int pos = 0; pos <= SERVO_CENTER; pos++)   { scanServo.write(pos); delay(10); }
  delay(500);
}

// ---------- Loop ----------
void loop() {
  long distance = readDistanceCm();
  Serial.print("Front: "); Serial.print(distance); Serial.println(" cm");

  if (distance > 0 && distance < STOP_DISTANCE) {
    stopMotors();                                   // too close
  } else if (personInRange(distance)) {
    drive(FORWARD_SPEED, FORWARD_SPEED);            // follow
  } else {
    stopMotors();                                   // lost the person: look around
    long leftDist  = lookAt(SERVO_LEFT);
    long rightDist = lookAt(SERVO_RIGHT);
    scanServo.write(SERVO_CENTER);
    delay(250);

    bool leftSeen  = personInRange(leftDist);
    bool rightSeen = personInRange(rightDist);

    if (leftSeen && (!rightSeen || leftDist <= rightDist)) {
      drive(-TURN_SPEED, TURN_SPEED);               // turn left
      delay(TURN_TIME);
      stopMotors();
    } else if (rightSeen) {
      drive(TURN_SPEED, -TURN_SPEED);               // turn right
      delay(TURN_TIME);
      stopMotors();
    }
  }
  delay(50);
}
