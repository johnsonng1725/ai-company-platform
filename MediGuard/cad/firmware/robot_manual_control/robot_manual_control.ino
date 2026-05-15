/*
  Scaled-down robot: manual keyboard control over Wi-Fi
  -----------------------------------------------------
  Board : LOLIN NodeMCU V3 (ESP8266)  ->  Arduino IDE board "NodeMCU 1.0 (ESP-12E Module)"
  Needs : ESP8266 board package (Boards Manager URL
          http://arduino.esp8266.com/stable/package_esp8266com_index.json). No extra libraries.

  The NodeMCU makes its own Wi-Fi network. Join it from a laptop or phone, open
  http://192.168.4.1 and HOLD keys to move (let go = stop):

      W / S        tracks forward / backward
      A / D        turn left / right (spin on the spot, or arc while W or S is held)
      R / F        arm up / down       (2 x GA12-N20 turning the M4 lead screws)
      T / G        gripper pitch up / down   (2 x MG90S, mirrored)
      Q / E        gripper open / close      (1 x MG90S)
      Space        stop everything

  The page also has touch buttons, a track-speed slider and an optional box for the
  ESP32-CAM stream URL. If the page stops talking (Wi-Fi drop, tab closed) for
  FAILSAFE_MS, all motors stop; the servos hold where they are.

  Motor drivers: written for drivers with two inputs per motor (IN1/IN2), e.g. L298N
  with the ENA/ENB jumpers left ON, MX1508, L9110S, DRV8833. Speed = PWM on one input.
*/

#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <Servo.h>

// ===================== Wi-Fi =====================
const char* AP_SSID = "RobotControl";
const char* AP_PASS = "robot1234";          // 8+ characters

// ===================== Pins =====================
// Chassis tracks: driver A, powered from the 9 V supply
const uint8_t LEFT_IN1  = D1;   // GPIO5
const uint8_t LEFT_IN2  = D2;   // GPIO4
const uint8_t RIGHT_IN1 = D5;   // GPIO14
const uint8_t RIGHT_IN2 = D6;   // GPIO12
// Arm lift: both N20 motors in parallel on one channel of driver B, powered from 6 V
const uint8_t ARM_IN1   = D7;   // GPIO13
const uint8_t ARM_IN2   = D8;   // GPIO15 (has a pull-down; fine for a driver input)
// Servos: signal wires only; servo power comes from the 6 V supply
const uint8_t PITCH_A_PIN = D3; // GPIO0  - pitch servo on the left of the bracket
const uint8_t PITCH_B_PIN = D4; // GPIO2  - pitch servo on the right (mounted mirrored)
const uint8_t GRIP_PIN    = D0; // GPIO16 - jaw open/close servo

// ===================== Tuning (change these on the robot) =====================
// Flip a direction if that motor runs the wrong way
const bool INVERT_LEFT  = false;
const bool INVERT_RIGHT = false;
const bool INVERT_ARM   = false;   // R should raise the arm

const int   PWM_MAX      = 255;
const float SPIN_FACTOR  = 0.75f;  // spin-on-the-spot speed (fraction of the slider)
const float ARC_INNER    = 0.35f;  // inner-track speed while arcing (W+A etc.)
const float ACCEL_PER_S  = 4.0f;   // track ramp: full speed change takes 1/4 s
const float ARM_SPEED    = 1.0f;   // arm motor duty (0..1). N20s are slow; keep it full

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

// ===================== State =====================
ESP8266WebServer server(80);
Servo pitchA, pitchB, grip;

bool kW, kS, kA, kD, kR, kF, kT, kG, kQ, kE;
float speedPct = 70;               // track speed slider, 0..100
uint32_t lastCmdMs = 0, lastCtrlMs = 0;

float leftCmd = 0, rightCmd = 0;   // ramped track outputs, -1..1
float pitchDeg = PITCH_START, gripDeg = GRIP_START;
int   pitchWritten = -1, gripWritten = -1;

// ===================== Web page =====================
const char PAGE[] PROGMEM = R"HTML(<!doctype html><html><head>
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
<div>Keys: <b>WASD</b> tracks &middot; <b>R/F</b> arm &middot; <b>T/G</b> pitch &middot; <b>Q/E</b> open/close &middot; <b>Space</b> stop</div>
<div style="margin-top:6px">Track speed <input id=sp type=range min=20 max=100 value=70> <span id=spv>70</span>%</div>
<div class=pads>
 <div><div class=lbl>Tracks</div><div class=pad>
  <span></span><button data-k=w>W</button><span></span>
  <button data-k=a>A</button><button data-k=s>S</button><button data-k=d>D</button></div></div>
 <div><div class=lbl>Arm / Pitch</div><div class=pad2>
  <button data-k=r>R<br>arm up</button><button data-k=t>T<br>pitch up</button>
  <button data-k=f>F<br>arm dn</button><button data-k=g>G<br>pitch dn</button></div></div>
 <div><div class=lbl>Gripper</div><div class=pad2>
  <button data-k=q>Q<br>open</button><button data-k=e>E<br>close</button></div></div>
</div>
<div id=st>connecting...</div>
<div style="margin-top:10px" class=lbl>ESP32-CAM stream URL (optional, e.g. http://192.168.4.2:81/stream)
 <br><input id=cu type=text> <button id=cb style="height:28px;padding:0 10px">Show</button></div>
<img id=cam>
<script>
const held=new Set(),KEYS='wasdrftgqe';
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
    analogWrite(in1, 0);
    analogWrite(in2, 0);
  } else if (v > 0) {
    analogWrite(in2, 0);
    analogWrite(in1, pwm);
  } else {
    analogWrite(in1, 0);
    analogWrite(in2, pwm);
  }
}

float rampTo(float cur, float target, float maxStep) {
  if (target > cur + maxStep) return cur + maxStep;
  if (target < cur - maxStep) return cur - maxStep;
  return target;
}

void allKeysUp() { kW = kS = kA = kD = kR = kF = kT = kG = kQ = kE = false; }

// ===================== Web handlers =====================
void handleRoot() { server.send_P(200, "text/html", PAGE); }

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
    }
  }
  if (server.hasArg("v")) speedPct = constrain(server.arg("v").toFloat(), 0.0f, 100.0f);
  lastCmdMs = millis();

  char buf[96];
  snprintf(buf, sizeof(buf), "keys[%s]  L %+4d%%  R %+4d%%  arm %s  pitch %d deg  grip %d deg",
           s.c_str(), (int)(leftCmd * 100), (int)(rightCmd * 100),
           kR && !kF ? "UP" : (kF && !kR ? "DOWN" : "-"), (int)pitchDeg, (int)gripDeg);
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

  // ---- Arm lift (no end stops: let go before the nut reaches the end of the screw) ----
  float a = (kR ? 1 : 0) - (kF ? 1 : 0);
  setMotor(ARM_IN1, ARM_IN2, a * ARM_SPEED, INVERT_ARM);

  // ---- Gripper pitch (two mirrored MG90S) ----
  float p = (kT ? 1 : 0) - (kG ? 1 : 0);
  if (PITCH_INVERT) p = -p;
  pitchDeg = constrain(pitchDeg + p * PITCH_RATE * dt, PITCH_MIN, PITCH_MAX);
  int pw = (int)(pitchDeg + 0.5f);
  if (pw != pitchWritten) {
    pitchA.write(pw);
    pitchB.write(constrain((int)(180 - pitchDeg + PITCH_B_TRIM + 0.5f), 0, 180));
    pitchWritten = pw;
  }

  // ---- Gripper open / close ----
  float g = (kE ? 1 : 0) - (kQ ? 1 : 0);          // E closes, Q opens
  float dir = (GRIP_CLOSED > GRIP_OPEN) ? 1 : -1;
  float lo = min(GRIP_OPEN, GRIP_CLOSED), hi = max(GRIP_OPEN, GRIP_CLOSED);
  gripDeg = constrain(gripDeg + g * dir * GRIP_RATE * dt, lo, hi);
  int gw = (int)(gripDeg + 0.5f);
  if (gw != gripWritten) { grip.write(gw); gripWritten = gw; }
}

// ===================== Setup / loop =====================
void setup() {
  Serial.begin(115200);
  Serial.println();

  const uint8_t motorPins[] = {LEFT_IN1, LEFT_IN2, RIGHT_IN1, RIGHT_IN2, ARM_IN1, ARM_IN2};
  for (uint8_t pin : motorPins) { pinMode(pin, OUTPUT); digitalWrite(pin, LOW); }
  analogWriteRange(PWM_MAX);
  analogWriteFreq(1000);

  pitchA.attach(PITCH_A_PIN, 500, 2400);   // MG90S pulse range
  pitchB.attach(PITCH_B_PIN, 500, 2400);
  grip.attach(GRIP_PIN, 500, 2400);
  control(0);                              // move servos to their start angles

  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASS);
  Serial.printf("Join Wi-Fi \"%s\" (password %s), then open http://%s\n",
                AP_SSID, AP_PASS, WiFi.softAPIP().toString().c_str());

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
