/*
  06 - Voice Controlled Robot (Bluetooth + phone voice app)
  ---------------------------------------------------------
  Speak a command into an Android "Arduino voice control" / "BT Voice Control"
  app. The app turns your voice into text and sends it over Bluetooth.

    "forward" / "go"      -> drive forward until "stop"
    "back" / "reverse"    -> drive backward until "stop"
    "left"                -> turn left for a moment
    "right"               -> turn right for a moment
    "stop"                -> stop

  Works with apps that send the words plain ("forward") or wrapped ("*forward#").

  Board : Arduino Uno
  Parts : L298N, HC-05 or HC-06 Bluetooth module, 4 DC motors
  Library: SoftwareSerial (built into the Arduino IDE)
  Wiring: same as project 04 (HC-05 TX -> pin 11, pin 12 -> divider -> HC-05 RX)
*/

#include <SoftwareSerial.h>

// ---------- Pins ----------
#define BT_RX 11
#define BT_TX 12

#define IN1 2   // left motors direction
#define ENA 3   // left motors speed (PWM)
#define IN2 4   // left motors direction
#define ENB 5   // right motors speed (PWM)
#define IN3 6   // right motors direction
#define IN4 7   // right motors direction

// ---------- Settings ----------
#define DRIVE_SPEED 170
#define TURN_SPEED  170
#define TURN_TIME   450    // ms for a voice "left" / "right" (about 90 degrees)
#define WORD_GAP     60    // ms of silence that ends one command

SoftwareSerial bt(BT_RX, BT_TX);
String command = "";
unsigned long lastChar = 0;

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

void runCommand(String cmd) {
  cmd.toLowerCase();
  Serial.print("Heard: "); Serial.println(cmd);

  if (cmd.indexOf("stop") >= 0) {
    stopMotors();
  } else if (cmd.indexOf("back") >= 0 || cmd.indexOf("reverse") >= 0) {   // checked before "go" so "go back" works
    drive(-DRIVE_SPEED, -DRIVE_SPEED);
  } else if (cmd.indexOf("left") >= 0) {
    drive(-TURN_SPEED, TURN_SPEED);
    delay(TURN_TIME);
    stopMotors();
  } else if (cmd.indexOf("right") >= 0) {
    drive(TURN_SPEED, -TURN_SPEED);
    delay(TURN_TIME);
    stopMotors();
  } else if (cmd.indexOf("forward") >= 0 || cmd.indexOf("go") >= 0) {
    drive(DRIVE_SPEED, DRIVE_SPEED);
  }
}

void setup() {
  Serial.begin(9600);
  bt.begin(9600);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT); pinMode(ENA, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT); pinMode(ENB, OUTPUT);
  stopMotors();
  Serial.println("Voice robot ready");
}

void loop() {
  while (bt.available()) {
    char c = bt.read();
    lastChar = millis();
    if (c == '#' || c == '\n' || c == '\r') {        // end of a command
      if (command.length() > 0) runCommand(command);
      command = "";
    } else if (c != '*') {
      command += c;
    }
  }
  // Apps that send no end marker: run the command after a short silence
  if (command.length() > 0 && millis() - lastChar > WORD_GAP) {
    runCommand(command);
    command = "";
  }
}
