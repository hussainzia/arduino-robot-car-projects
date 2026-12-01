/*
  04 - Bluetooth Controlled Robot (HC-05 / HC-06)
  -----------------------------------------------
  Drive the robot from an Android phone with any "Arduino Bluetooth RC Car"
  style app. It understands the usual one-letter commands:

    F forward      B backward     L left         R right
    G forward-left I forward-right H back-left   J back-right
    S stop         0-9 speed (0 = slow, 9 = fast), q = full speed

  Bluetooth uses pins 11/12 (SoftwareSerial), so you do NOT need to unplug
  the module when uploading code.

  Board : Arduino Uno
  Parts : L298N, HC-05 or HC-06 Bluetooth module, 4 DC motors
  Library: SoftwareSerial (built into the Arduino IDE)

  Wiring note: HC-05 RX is 3.3 V logic. Connect Arduino pin 12 to HC-05 RX
  through a voltage divider (1 kOhm from pin 12, 2 kOhm to GND).
*/

#include <SoftwareSerial.h>

// ---------- Pins ----------
#define BT_RX 11   // Arduino receives on 11  <- HC-05 TX
#define BT_TX 12   // Arduino sends on 12     -> HC-05 RX (through divider)

#define IN1 2   // left motors direction
#define ENA 3   // left motors speed (PWM)
#define IN2 4   // left motors direction
#define ENB 5   // right motors speed (PWM)
#define IN3 6   // right motors direction
#define IN4 7   // right motors direction

#define SIGNAL_TIMEOUT 1000   // ms - stop if no command arrives (safety). Set 0 if your app sends a command only once per button press.

SoftwareSerial bt(BT_RX, BT_TX);
int speed = 180;
unsigned long lastCommand = 0;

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

void handleCommand(char c) {
  int half = speed / 3;
  switch (c) {
    case 'F': drive(speed, speed);   break;
    case 'B': drive(-speed, -speed); break;
    case 'L': drive(-speed, speed);  break;
    case 'R': drive(speed, -speed);  break;
    case 'G': drive(half, speed);    break;   // forward-left
    case 'I': drive(speed, half);    break;   // forward-right
    case 'H': drive(-half, -speed);  break;   // back-left
    case 'J': drive(-speed, -half);  break;   // back-right
    case 'S': stopMotors();          break;
    case 'q': speed = 255;           break;
    default:
      if (c >= '0' && c <= '9') speed = map(c - '0', 0, 9, 100, 255);
      else return;                              // ignore unknown characters
  }
  lastCommand = millis();
}

void setup() {
  Serial.begin(9600);
  bt.begin(9600);                               // default HC-05/HC-06 baud rate
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT); pinMode(ENB, OUTPUT);
  stopMotors();
  Serial.println("Bluetooth robot ready - pair with HC-05 (PIN 1234 or 0000)");
}

void loop() {
  while (bt.available()) {
    char c = bt.read();
    Serial.write(c);
    handleCommand(c);
  }
  if (SIGNAL_TIMEOUT > 0 && millis() - lastCommand > SIGNAL_TIMEOUT) stopMotors();   // lost connection
}
