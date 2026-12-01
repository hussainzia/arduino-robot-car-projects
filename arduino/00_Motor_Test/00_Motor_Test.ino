/*
  00 - Motor Test
  ---------------
  Run this FIRST after wiring the robot. It checks that all four motors work
  and spin the right way:  forward -> backward -> left -> right -> stop.

  If a side spins the wrong way, swap that side's two motor wires on the
  L298N output terminal (or swap IN1<->IN2 / IN3<->IN4 in the pin list below).

  Board : Arduino Uno
  Driver: L298N (remove the ENA / ENB jumpers)
*/

// ---------- L298N pins ----------
#define IN1 2   // left motors direction
#define ENA 3   // left motors speed (PWM)
#define IN2 4   // left motors direction
#define ENB 5   // right motors speed (PWM)
#define IN3 6   // right motors direction
#define IN4 7   // right motors direction

#define TEST_SPEED 160   // 0-255
#define STEP_TIME 1500   // ms for each movement

// Drive both sides. Speed -255..255 (negative = backward).
void drive(int left, int right) {
  digitalWrite(IN1, left >= 0 ? HIGH : LOW);
  digitalWrite(IN2, left >= 0 ? LOW : HIGH);
  analogWrite(ENA, constrain(abs(left), 0, 255));

  digitalWrite(IN3, right >= 0 ? HIGH : LOW);
  digitalWrite(IN4, right >= 0 ? LOW : HIGH);
  analogWrite(ENB, constrain(abs(right), 0, 255));
}

void stopMotors() {
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}

void step(const char *name, int left, int right) {
  Serial.println(name);
  drive(left, right);
  delay(STEP_TIME);
  stopMotors();
  delay(700);
}

void setup() {
  Serial.begin(9600);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT); pinMode(ENB, OUTPUT);
  stopMotors();
  Serial.println("Motor test starts in 3 seconds - lift the wheels off the ground!");
  delay(3000);
}

void loop() {
  step("Forward",   TEST_SPEED,  TEST_SPEED);
  step("Backward", -TEST_SPEED, -TEST_SPEED);
  step("Left",     -TEST_SPEED,  TEST_SPEED);
  step("Right",     TEST_SPEED, -TEST_SPEED);
  Serial.println("Done - repeating in 3 seconds");
  delay(3000);
}
