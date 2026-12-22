/*
  MG996R single-servo test (ESP32 DevKit, esp32 board package 3.x, no libraries)
  ----------------------------------------------------------------------------
  Wiring:  servo orange/yellow -> GPIO 18   (arm servo A pin in the main sketch)
           servo red           -> +6 V servo supply (UBEC 6 V >= 5 A, or 4 x NiMH AA)
           servo brown         -> supply GND, AND joined to ESP32 GND
  Never power the MG996R from the ESP32's 5V/3V3 pins.

  Open Serial Monitor at 115200 baud, line ending "Newline", and type:
      90        go to 90 degrees (any number 0..180), moving at the set speed
      s         sweep slowly MIN_DEG <-> MAX_DEG until you send another command
      c         centre (90)
      v 30      set speed to 30 degrees per second (1..300)
      u 1500    send a raw pulse width in microseconds (500..2500), no ramp
      o         off: stop sending pulses (the servo goes limp)
      ?         print the current state

  At power-on the servo jumps to START_DEG (a hobby servo can't report where it is).
  Test with the pinion OFF, or with the arm free to move.
*/

const uint8_t  SERVO_PIN = 18;
const int      MIN_US = 500, MAX_US = 2500;   // MG996R: 0..180 degrees
const float    START_DEG = 90;
const float    MIN_DEG = 20, MAX_DEG = 160;   // sweep limits
const uint32_t SERVO_HZ = 50;
const uint8_t  SERVO_BITS = 14;

float target = START_DEG, pos = START_DEG, speedDps = 60;
bool  sweeping = false, enabled = true;
String line;
uint32_t lastMs = 0;

void writeUs(int us) {
  us = constrain(us, MIN_US, MAX_US);
  ledcWrite(SERVO_PIN, (uint32_t)us * ((1UL << SERVO_BITS) - 1) / (1000000UL / SERVO_HZ));
}
int degToUs(float deg) { return MIN_US + (int)((MAX_US - MIN_US) * constrain(deg, 0.0f, 180.0f) / 180.0f + 0.5f); }

void printState() {
  Serial.printf("pos %.1f deg (%d us)  target %.1f  speed %.0f deg/s  %s%s\n",
                pos, degToUs(pos), target, speedDps, enabled ? "ON" : "OFF", sweeping ? "  sweeping" : "");
}

void handle(String cmd) {
  cmd.trim();
  if (cmd.length() == 0) return;
  char c = cmd[0];
  if (c == 's') { sweeping = true; enabled = true; target = MAX_DEG; Serial.println("sweep"); }
  else if (c == 'c') { sweeping = false; enabled = true; target = 90; Serial.println("centre"); }
  else if (c == 'o') { sweeping = false; enabled = false; ledcWrite(SERVO_PIN, 0); Serial.println("off (no pulses)"); }
  else if (c == 'v') { speedDps = constrain(cmd.substring(1).toFloat(), 1.0f, 300.0f); Serial.printf("speed %.0f deg/s\n", speedDps); }
  else if (c == 'u') {
    int us = constrain((int)cmd.substring(1).toInt(), MIN_US, MAX_US);
    sweeping = false; enabled = true;
    pos = target = (us - MIN_US) * 180.0f / (MAX_US - MIN_US);
    writeUs(us); Serial.printf("raw %d us\n", us);
  }
  else if (c == '?') printState();
  else if (isDigit(c)) { sweeping = false; enabled = true; target = constrain(cmd.toFloat(), 0.0f, 180.0f); Serial.printf("go %.0f\n", target); }
  else Serial.println("commands: <0..180>  s  c  v <deg/s>  u <us>  o  ?");
}

void setup() {
  Serial.begin(115200);
  ledcAttach(SERVO_PIN, SERVO_HZ, SERVO_BITS);
  writeUs(degToUs(pos));
  delay(300);
  Serial.println("\nMG996R test on GPIO 18. Type a number 0..180, or s / c / v / u / o / ?");
  printState();
  lastMs = millis();
}

void loop() {
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') { handle(line); line = ""; }
    else if (line.length() < 32) line += ch;
  }
  uint32_t now = millis();
  if (now - lastMs < 20) return;                  // 50 Hz update
  float dt = (now - lastMs) / 1000.0f; lastMs = now;
  if (!enabled) return;
  float step = speedDps * dt;
  if (fabsf(target - pos) <= step) {
    pos = target;
    if (sweeping) target = (target >= MAX_DEG) ? MIN_DEG : MAX_DEG;
  } else pos += (target > pos) ? step : -step;
  writeUs(degToUs(pos));
}
