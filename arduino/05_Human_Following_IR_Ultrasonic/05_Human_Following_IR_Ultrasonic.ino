/*
  05 - Human Following Robot (IR + Ultrasonic)
  --------------------------------------------
  The classic "follow-me" design: an HC-SR04 looks straight ahead and two IR
  obstacle sensors look to the front-left and front-right.

    hand / person 5-30 cm ahead    -> drive forward
    closer than 5 cm               -> stop
    only the LEFT IR sees you      -> turn left
    only the RIGHT IR sees you     -> turn right
    nothing detected               -> stop

  No servo needed for this version.

  Board : Arduino Uno
  Parts : L298N, HC-SR04, 2x IR obstacle sensor modules (FC-51 type), 4 DC motors
  Tip   : turn each IR module's pot so it detects a hand at about 15-20 cm.
*/

// ---------- Pins ----------
#define ECHO_PIN 9
#define TRIG_PIN 10
#define IR_LEFT  A0
#define IR_RIGHT A1

#define IN1 2   // left motors direction
#define ENA 3   // left motors speed (PWM)
#define IN2 4   // left motors direction
#define ENB 5   // right motors speed (PWM)
#define IN3 6   // right motors direction
#define IN4 7   // right motors direction

// ---------- Settings ----------
#define DETECTED LOW          // IR obstacle modules output LOW when they see something
#define MIN_DISTANCE   5      // cm
#define MAX_DISTANCE  30      // cm
#define FORWARD_SPEED 140
#define TURN_SPEED    160

long readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long duration = pulseIn(ECHO_PIN, HIGH, 30000UL);
  return duration / 58;                    // 0 = nothing in range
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
  pinMode(IR_LEFT, INPUT);
  pinMode(IR_RIGHT, INPUT);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT); pinMode(ENB, OUTPUT);
  stopMotors();
  delay(1000);
}

void loop() {
  long distance = readDistanceCm();
  bool leftSees  = digitalRead(IR_LEFT)  == DETECTED;
  bool rightSees = digitalRead(IR_RIGHT) == DETECTED;

  Serial.print("Dist: "); Serial.print(distance);
  Serial.print("  L: "); Serial.print(leftSees);
  Serial.print("  R: "); Serial.println(rightSees);

  if (distance > 0 && distance < MIN_DISTANCE) {
    stopMotors();                                      // too close
  } else if (distance >= MIN_DISTANCE && distance <= MAX_DISTANCE) {
    drive(FORWARD_SPEED, FORWARD_SPEED);               // straight ahead
  } else if (leftSees && !rightSees) {
    drive(-TURN_SPEED, TURN_SPEED);                    // person on the left
    delay(120);
  } else if (rightSees && !leftSees) {
    drive(TURN_SPEED, -TURN_SPEED);                    // person on the right
    delay(120);
  } else {
    stopMotors();                                      // nobody there
  }
  delay(40);
}
