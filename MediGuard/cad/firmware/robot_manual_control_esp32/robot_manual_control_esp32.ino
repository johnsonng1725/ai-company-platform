/*
  Scaled-down robot: manual keyboard control over Wi-Fi  (ESP32 version)
  ----------------------------------------------------------------------
  Board : ESP32 DevKit (ESP32-WROOM-32)  ->  Arduino IDE board "ESP32 Dev Module"
  Needs : esp32 board package 3.x (by Espressif). No extra libraries: motors and
          servos are driven with the ESP32's own LEDC PWM.

  Same controls and web page as the NodeMCU (ESP8266) version in
  ../robot_manual_control.
  Wi-Fi: with HOME_SSID empty (default) the ESP32 makes its own network
  "RobotControl": join it and open http://192.168.4.1. With HOME_SSID/HOME_PASS
  filled in, it joins your Wi-Fi instead; Serial Monitor (115200) prints the
  address to open. HOLD keys to move (let go = stop):

      W / S        tracks forward / backward
      A / D        turn left / right (spin on the spot, or arc while W or S is held)
      R / F        arm up / down       (2 x MG996R through the 2:1 gears, a mirrored pair)
      I / K        trim the right arm servo +/- (to stop the two sides fighting; the page
                   shows the value: copy it into ARM_B_TRIM)
      T / G        gripper pitch up / down   (2 x MG90S, mirrored)
      Q / E        gripper open / close      (1 x MG90S)
      Space        stop everything

  If the page stops talking for FAILSAFE_MS, the tracks stop; servos hold.

  Track driver: two inputs per motor (IN1/IN2), e.g. L298N with the ENA/ENB
  jumpers ON, MX1508, L9110S, DRV8833. Speed = PWM on one input.

  Arm: each MG996R drives a 20-tooth gear that turns the arm's 40-tooth gear, so
  the arm moves HALF the servo angle. All arm angles below are SERVO angles.
  At power-on the arm servos get no pulses (limp) until R or F is first pressed; then
  they go to ARM_START. Fit the gears with the arm resting at its lowest point and the
  servos at ARM_START (see the README).
*/

#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>

// ===================== Wi-Fi =====================
// 1) Your home Wi-Fi (2.4 GHz). The robot JOINS this network. Type straight quotes " "
//    (not curly “ ”). Leave HOME_SSID empty "" to skip straight to the robot's own network.
const char* HOME_SSID = "";
const char* HOME_PASS = "";
const uint32_t HOME_TIMEOUT_MS = 15000;     // give up on home Wi-Fi after this long
// 2) Fallback: if home Wi-Fi fails, the robot MAKES its own network with this name.
//    Do not put your home Wi-Fi name here.
const char* AP_SSID = "RobotControl";
const char* AP_PASS = "robot1234";          // 8+ characters
const char* HOSTNAME = "robot";             // page also at http://robot.local

// ===================== Pins (GPIO numbers, as printed on most ESP32 DevKits) =====================
// None of these are boot-strapping or flash pins, so nothing needs unplugging to upload.
// Chassis tracks: 2 x 12 V XR25-370 on an L298N, powered straight from a 3S (11.1 V) pack
const uint8_t LEFT_IN1  = 25;
const uint8_t LEFT_IN2  = 26;
const uint8_t RIGHT_IN1 = 32;
const uint8_t RIGHT_IN2 = 33;
// Servos: signal wires only; servo power comes from the 6 V supply (5 A or more)
const uint8_t ARM_A_PIN   = 18; // arm servo on the left side (MG996R)
const uint8_t ARM_B_PIN   = 19; // arm servo on the right side (MG996R, mirrored)
const uint8_t PITCH_A_PIN = 21; // pitch servo on the left of the bracket
const uint8_t PITCH_B_PIN = 22; // pitch servo on the right (mounted mirrored)
const uint8_t GRIP_PIN    = 23; // jaw open/close servo

// ===================== Tuning (change these on the robot) =====================
// Flip a direction if that motor runs the wrong way
const bool INVERT_LEFT  = false;
const bool INVERT_RIGHT = false;

const int   PWM_MAX      = 255;
const float SPIN_FACTOR  = 0.75f;  // spin-on-the-spot speed (fraction of the slider)
const float ARC_INNER    = 0.35f;  // inner-track speed while arcing (W+A etc.)
const float ACCEL_PER_S  = 4.0f;   // track ramp: full speed change takes 1/4 s

// Arm: servo A's angle. Servo B gets the mirror (180 - angle) + ARM_B_TRIM.
// The arm moves half these numbers: 140 degrees of servo = 70 degrees of arm.
const float ARM_START    = 20;     // power-on angle = arm resting at its lowest point
const float ARM_MIN      = 20;     // lowest the arm may go
const float ARM_MAX      = 160;    // highest. Raise slowly while testing; stop before anything hits.
const float ARM_RATE     = 30;     // servo degrees per second at full speed (= 15 deg/s of arm)
const float ARM_ACCEL    = 60;     // servo degrees per second^2: eases in and out, so the 30 cm arm doesn't jerk
const float ARM_B_TRIM   = 0;      // degrees added to servo B; tune live with I/K, then copy here
const float TRIM_RATE    = 4;      // I/K trim speed, degrees per second
const bool  ARM_INVERT   = false;  // flip if R lowers the arm
// Soft start: at power-on the two MG996R get NO pulses (0% PWM duty), so they stay limp
// and draw almost no current. They switch on the first time R or F is pressed.
// Set to true to hold the arm at ARM_START from power-on instead.
const bool  ARM_HOLD_AT_START = false;

// Pitch: angle of servo A. Servo B gets the mirror (180 - angle) + its trim.
const float PITCH_START  = 90;
const float PITCH_MIN    = 20;
const float PITCH_MAX    = 160;
const float PITCH_RATE   = 60;     // degrees per second while T/G is held
const float PITCH_B_TRIM = 0;      // nudge if the two pitch servos fight each other
const bool  PITCH_INVERT = false;  // flip if T pitches down

// Gripper jaws
const float GRIP_OPEN    = 40;     // angle for fully open
const float GRIP_CLOSED  = 130;    // angle for fully closed (don't let it stall hard on the ball)
const float GRIP_START   = GRIP_OPEN;
const float GRIP_RATE    = 90;     // degrees per second while Q/E is held

const uint32_t FAILSAFE_MS = 500;  // stop motors if no command for this long
const uint32_t CONTROL_MS  = 20;   // control loop period

// ===================== PWM (LEDC) =====================
const uint32_t MOTOR_PWM_HZ  = 1000;   // L298N-friendly; 20000 is quieter on MOSFET drivers
const uint8_t  MOTOR_PWM_BITS = 8;     // 0..255 (= PWM_MAX)
const uint32_t SERVO_HZ      = 50;
const uint8_t  SERVO_BITS    = 14;     // 0..16383 over 20 ms
const int      SERVO_MIN_US  = 500;    // MG90S pulse range
const int      SERVO_MAX_US  = 2400;
const int      ARM_MIN_US    = 500;    // MG996R pulse range (0..180 degrees)
const int      ARM_MAX_US    = 2500;

void servoWriteUs(uint8_t pin, float deg, int minUs, int maxUs) {
  deg = constrain(deg, 0.0f, 180.0f);
  uint32_t us = minUs + (uint32_t)((maxUs - minUs) * deg / 180.0f + 0.5f);
  ledcWrite(pin, us * ((1UL << SERVO_BITS) - 1) / (1000000UL / SERVO_HZ));
}
void servoWrite(uint8_t pin, int deg) { servoWriteUs(pin, deg, SERVO_MIN_US, SERVO_MAX_US); }

// ===================== State =====================
WebServer server(80);

bool kW, kS, kA, kD, kR, kF, kT, kG, kQ, kE, kI, kK;
float speedPct = 100;              // track speed slider, 0..100 (default: full power)
uint32_t lastCmdMs = 0, lastCtrlMs = 0;

float leftCmd = 0, rightCmd = 0;   // ramped track outputs, -1..1
float armDeg = ARM_START, armVel = 0, armTrim = ARM_B_TRIM;   // servo A angle, its speed, servo B trim
float armWrittenA = -1, armWrittenB = -1;
bool  armActive = ARM_HOLD_AT_START;   // false = arm servos get no pulses yet
float pitchDeg = PITCH_START, gripDeg = GRIP_START;
int   pitchWritten = -1, gripWritten = -1;

// ===================== Web page =====================
const char PAGE[] = R"HTML(<!doctype html><html><head>
<meta name=viewport content="width=device-width,initial-scale=1,user-scalable=no">
<title>Robot</title><style>
body{font-family:sans-serif;background:#1d1f24;color:#eee;margin:0;padding:12px;user-select:none;-webkit-user-select:none}
h1{font-size:18px;margin:0 0 8px}#st{font-family:monospace;color:#9fd}
.pads{display:flex;flex-wrap:wrap;gap:18px;margin:12px 0}
.pad{display:grid;grid-template-columns:repeat(3,64px);grid-auto-rows:64px;gap:6px}
.pad2{display:grid;grid-template-columns:64px 64px;grid-auto-rows:64px;gap:6px}
button{font-size:15px;border:0;border-radius:10px;background:#3a3f4a;color:#eee;touch-action:none}
button.on{background:#e0a030;color:#111}.lbl{font-size:12px;color:#aaa;margin-bottom:4px}
#cam{max-width:100%;border-radius:8px;margin-top:8px;display:none}input[type=text]{width:260px}
</style></head><body>
<h1>Robot manual control</h1>
<div>Keys: <b>WASD</b> tracks &middot; <b>R/F</b> arm &middot; <b>I/K</b> arm trim &middot; <b>T/G</b> pitch &middot; <b>Q/E</b> open/close &middot; <b>Space</b> stop</div>
<div style="margin-top:6px">Track speed <input id=sp type=range min=20 max=100 value=100> <span id=spv>100</span>%</div>
<div class=pads>
 <div><div class=lbl>Tracks</div><div class=pad>
  <span></span><button data-k=w>W</button><span></span>
  <button data-k=a>A</button><button data-k=s>S</button><button data-k=d>D</button></div></div>
 <div><div class=lbl>Arm / Pitch</div><div class=pad2>
  <button data-k=r>R<br>arm up</button><button data-k=t>T<br>pitch up</button>
  <button data-k=f>F<br>arm dn</button><button data-k=g>G<br>pitch dn</button></div></div>
 <div><div class=lbl>Arm trim (right servo)</div><div class=pad2>
  <button data-k=i>I<br>trim +</button><button data-k=k>K<br>trim -</button></div></div>
 <div><div class=lbl>Gripper</div><div class=pad2>
  <button data-k=q>Q<br>open</button><button data-k=e>E<br>close</button></div></div>
</div>
<div id=st>connecting...</div>
<div style="margin-top:10px" class=lbl>ESP32-CAM stream URL (optional, e.g. http://192.168.4.2:81/stream)
 <br><input id=cu type=text> <button id=cb style="height:28px;padding:0 10px">Show</button></div>
<img id=cam>
<script>
const held=new Set(),KEYS='wasdrftgqeik';
const btns={};document.querySelectorAll('button[data-k]').forEach(b=>{const k=b.dataset.k;btns[k]=b;
 const on=e=>{e.preventDefault();held.add(k);paint()},off=e=>{held.delete(k);paint()};
 b.addEventListener('pointerdown',on);['pointerup','pointerleave','pointercancel'].forEach(t=>b.addEventListener(t,off));});
function paint(){for(const k in btns)btns[k].classList.toggle('on',held.has(k))}
document.addEventListener('keydown',e=>{if(e.target.tagName=='INPUT'&&e.target.type=='text')return;
 const k=e.key.toLowerCase();if(k==' '){held.clear();paint();send();e.preventDefault();return}
 if(k.length==1&&KEYS.includes(k)){held.add(k);paint();e.preventDefault()}});
document.addEventListener('keyup',e=>{held.delete(e.key.toLowerCase());paint()});
window.addEventListener('blur',()=>{held.clear();paint()});
const sp=document.getElementById('sp'),spv=document.getElementById('spv');sp.oninput=()=>spv.textContent=sp.value;
let busy=false;async function send(){if(busy)return;busy=true;
 try{const r=await fetch('/k?s='+[...held].join('')+'&v='+sp.value,{cache:'no-store'});
  document.getElementById('st').textContent=await r.text()}catch(e){document.getElementById('st').textContent='no link to robot'}
 busy=false}
setInterval(send,100);
const cu=document.getElementById('cu'),cam=document.getElementById('cam');cu.value=localStorage.cam||'';
function showCam(){localStorage.cam=cu.value;if(cu.value){cam.src=cu.value;cam.style.display='block'}else cam.style.display='none'}
document.getElementById('cb').onclick=showCam;if(cu.value)showCam();
</script></body></html>)HTML";

// ===================== Motors =====================
void setMotor(uint8_t in1, uint8_t in2, float v, bool invert) {
  if (invert) v = -v;
  v = constrain(v, -1.0f, 1.0f);
  int pwm = (int)(fabsf(v) * PWM_MAX + 0.5f);
  if (pwm == 0) {                       // coast
    ledcWrite(in1, 0);
    ledcWrite(in2, 0);
  } else if (v > 0) {
    ledcWrite(in2, 0);
    ledcWrite(in1, pwm);
  } else {
    ledcWrite(in1, 0);
    ledcWrite(in2, pwm);
  }
}

float rampTo(float cur, float target, float maxStep) {
  if (target > cur + maxStep) return cur + maxStep;
  if (target < cur - maxStep) return cur - maxStep;
  return target;
}

void allKeysUp() { kW = kS = kA = kD = kR = kF = kT = kG = kQ = kE = kI = kK = false; }

// ===================== Web handlers =====================
void handleRoot() { server.send(200, "text/html", PAGE); }

void handleKeys() {
  String s = server.arg("s");
  allKeysUp();
  for (size_t i = 0; i < s.length(); i++) {
    switch (s[i]) {
      case 'w': kW = true; break;  case 's': kS = true; break;
      case 'a': kA = true; break;  case 'd': kD = true; break;
      case 'r': kR = true; break;  case 'f': kF = true; break;
      case 't': kT = true; break;  case 'g': kG = true; break;
      case 'q': kQ = true; break;  case 'e': kE = true; break;
      case 'i': kI = true; break;  case 'k': kK = true; break;
    }
  }
  if (server.hasArg("v")) speedPct = constrain(server.arg("v").toFloat(), 0.0f, 100.0f);
  lastCmdMs = millis();

  char buf[160];
  snprintf(buf, sizeof(buf), "keys[%s]  L %+4d%%  R %+4d%%  arm servo %d deg (arm %+d)  trim %+.1f  pitch %d  grip %d",
           s.c_str(), (int)(leftCmd * 100), (int)(rightCmd * 100),
           (int)(armDeg + 0.5f), (int)((armDeg - ARM_MIN) / 2), armTrim,
           (int)pitchDeg, (int)gripDeg);
  server.send(200, "text/plain", buf);
}

// ===================== Control loop =====================
void control(float dt) {
  if (millis() - lastCmdMs > FAILSAFE_MS) allKeysUp();

  // ---- Tracks ----
  float t = (kW ? 1 : 0) - (kS ? 1 : 0);   // throttle
  float r = (kD ? 1 : 0) - (kA ? 1 : 0);   // turn (+ = right)
  float L, R;
  if (t != 0) {                            // drive, arcing if A/D also held
    L = t * (r < 0 ? ARC_INNER : 1.0f);
    R = t * (r > 0 ? ARC_INNER : 1.0f);
  } else {                                 // spin on the spot
    L =  r * SPIN_FACTOR;
    R = -r * SPIN_FACTOR;
  }
  float k = speedPct / 100.0f;
  leftCmd  = rampTo(leftCmd,  L * k, ACCEL_PER_S * dt);
  rightCmd = rampTo(rightCmd, R * k, ACCEL_PER_S * dt);
  setMotor(LEFT_IN1,  LEFT_IN2,  leftCmd,  INVERT_LEFT);
  setMotor(RIGHT_IN1, RIGHT_IN2, rightCmd, INVERT_RIGHT);

  // ---- Arm lift: two MG996R, mirrored, through 2:1 gears ----
  // Speed ramps up and down (ARM_ACCEL) and slows before each limit, so the long arm
  // never starts or stops with a jerk. Servos hold their angle when no key is held.
  float a = (kR ? 1 : 0) - (kF ? 1 : 0);
  if (ARM_INVERT) a = -a;
  float vTarget = a * ARM_RATE;
  float vStop = sqrtf(2 * ARM_ACCEL * fmaxf(0.0f, vTarget > 0 ? ARM_MAX - armDeg : armDeg - ARM_MIN));
  vTarget = constrain(vTarget, -vStop, vStop);              // brake in time for the limit
  armVel = rampTo(armVel, vTarget, ARM_ACCEL * dt);
  armDeg = constrain(armDeg + armVel * dt, ARM_MIN, ARM_MAX);
  if (armDeg <= ARM_MIN || armDeg >= ARM_MAX) armVel = 0;
  armTrim += ((kI ? 1 : 0) - (kK ? 1 : 0)) * TRIM_RATE * dt;
  armTrim = constrain(armTrim, -20.0f, 20.0f);
  float bDeg = 180 - armDeg + armTrim;
  if (!armActive && (kR || kF)) armActive = true;           // first R/F press wakes the arm servos
  if (armActive && (fabsf(armDeg - armWrittenA) >= 0.1f || fabsf(bDeg - armWrittenB) >= 0.1f)) {
    servoWriteUs(ARM_A_PIN, armDeg, ARM_MIN_US, ARM_MAX_US);
    servoWriteUs(ARM_B_PIN, bDeg,   ARM_MIN_US, ARM_MAX_US);
    armWrittenA = armDeg; armWrittenB = bDeg;
  }

  // ---- Gripper pitch (two mirrored MG90S) ----
  float p = (kT ? 1 : 0) - (kG ? 1 : 0);
  if (PITCH_INVERT) p = -p;
  pitchDeg = constrain(pitchDeg + p * PITCH_RATE * dt, PITCH_MIN, PITCH_MAX);
  int pw = (int)(pitchDeg + 0.5f);
  if (pw != pitchWritten) {
    servoWrite(PITCH_A_PIN, pw);
    servoWrite(PITCH_B_PIN, constrain((int)(180 - pitchDeg + PITCH_B_TRIM + 0.5f), 0, 180));
    pitchWritten = pw;
  }

  // ---- Gripper open / close ----
  float g = (kE ? 1 : 0) - (kQ ? 1 : 0);          // E closes, Q opens
  float dir = (GRIP_CLOSED > GRIP_OPEN) ? 1 : -1;
  float lo = min(GRIP_OPEN, GRIP_CLOSED), hi = max(GRIP_OPEN, GRIP_CLOSED);
  gripDeg = constrain(gripDeg + g * dir * GRIP_RATE * dt, lo, hi);
  int gw = (int)(gripDeg + 0.5f);
  if (gw != gripWritten) { servoWrite(GRIP_PIN, gw); gripWritten = gw; }
}

// ===================== Setup / loop =====================
void setup() {
  Serial.begin(115200);
  Serial.println();

  const uint8_t motorPins[] = {LEFT_IN1, LEFT_IN2, RIGHT_IN1, RIGHT_IN2};
  for (uint8_t pin : motorPins) {
    ledcAttach(pin, MOTOR_PWM_HZ, MOTOR_PWM_BITS);
    ledcWrite(pin, 0);
  }
  ledcAttach(PITCH_A_PIN, SERVO_HZ, SERVO_BITS);
  ledcAttach(PITCH_B_PIN, SERVO_HZ, SERVO_BITS);
  ledcAttach(GRIP_PIN,    SERVO_HZ, SERVO_BITS);
  ledcAttach(ARM_A_PIN,   SERVO_HZ, SERVO_BITS);
  ledcAttach(ARM_B_PIN,   SERVO_HZ, SERVO_BITS);
  control(0);                              // move servos to their start angles (arm: only if ARM_HOLD_AT_START)

  bool onHome = false;
  if (strlen(HOME_SSID) > 0) {
    WiFi.mode(WIFI_STA);
    WiFi.setHostname(HOSTNAME);
    WiFi.begin(HOME_SSID, HOME_PASS);
    Serial.printf("Joining \"%s\"", HOME_SSID);
    uint32_t t0 = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - t0 < HOME_TIMEOUT_MS) {
      delay(250);
      Serial.print('.');
    }
    Serial.println();
    onHome = (WiFi.status() == WL_CONNECTED);
  }
  if (onHome) {
    Serial.printf("Connected. On a device on the same Wi-Fi, open http://%s  (or http://%s.local)\n",
                  WiFi.localIP().toString().c_str(), HOSTNAME);
  } else {
    if (strlen(HOME_SSID) > 0) Serial.println("Home Wi-Fi failed; starting the robot's own network.");
    WiFi.disconnect(true);
    WiFi.mode(WIFI_AP);
    WiFi.softAP(AP_SSID, AP_PASS);
    Serial.printf("Join Wi-Fi \"%s\" (password %s), then open http://%s\n",
                  AP_SSID, AP_PASS, WiFi.softAPIP().toString().c_str());
  }
  if (MDNS.begin(HOSTNAME)) MDNS.addService("http", "tcp", 80);

  server.on("/", handleRoot);
  server.on("/k", handleKeys);
  server.begin();
  lastCtrlMs = millis();
}

void loop() {
  server.handleClient();
  uint32_t now = millis();
  if (now - lastCtrlMs >= CONTROL_MS) {
    control((now - lastCtrlMs) / 1000.0f);
    lastCtrlMs = now;
  }
}
