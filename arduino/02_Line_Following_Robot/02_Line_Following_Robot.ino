/*
  02 - Line Following Robot (2 IR sensors)
  ----------------------------------------
  Follows a black line on a white floor. Two IR sensor modules point down,
  one on each side of the line:

    both on white   -> forward
    left on black   -> turn left
    right on black  -> turn right
    both on black   -> stop (end of track / crossing)

  Board : Arduino Uno
  Parts : L298N, 2x IR sensor modules (TCRT5000 / FC-51 type), 4 DC motors
  Tip   : adjust each IR module's blue pot so its LED switches cleanly
          between the black line and the white floor.
*/

// ---------- Pins ----------
#define IR_LEFT  A0
#define IR_RIGHT A1

#define IN1 2   // left motors direction
#define ENA 3   // left motors speed (PWM)
#define IN2 4   // left motors direction
#define ENB 5   // right motors speed (PWM)
#define IN3 6   // right motors direction
#define IN4 7   // right motors direction

// ---------- Settings ----------
#define BLACK HIGH           // most IR modules output HIGH over black. If yours is opposite, set this to LOW.
#define BASE_SPEED   120     // straight-line speed (0-255)
#define TURN_FORWARD 140     // outer wheels while turning
#define TURN_BACK     90     // inner wheels go backward while turning (sharper turns)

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
  pinMode(IR_LEFT, INPUT);
  pinMode(IR_RIGHT, INPUT);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT); pinMode(ENB, OUTPUT);
  stopMotors();
  delay(1000);
}

void loop() {
  bool leftBlack  = digitalRead(IR_LEFT)  == BLACK;
  bool rightBlack = digitalRead(IR_RIGHT) == BLACK;

  if (leftBlack && rightBlack) {
    stopMotors();                                   // end of track / crossing
  } else if (leftBlack) {
    drive(-TURN_BACK, TURN_FORWARD);                // line is under the left sensor
  } else if (rightBlack) {
    drive(TURN_FORWARD, -TURN_BACK);                // line is under the right sensor
  } else {
    drive(BASE_SPEED, BASE_SPEED);                  // line is between the sensors
  }

  // Uncomment to see the sensor readings in the Serial Monitor:
  // Serial.print(leftBlack); Serial.print(" "); Serial.println(rightBlack);
}
