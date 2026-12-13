// =============================================================================
//  Soldering fume extractor controller  -  RP2040-Zero (arduino-pico, PlatformIO)
// =============================================================================
//
//  WHAT THIS PROGRAM DOES
//  ----------------------
//  It controls a 12 V, 4-wire PC fan (PWM speed control, TACH feedback) and a
//  strip of 8 WS2812B addressable LEDs, using two rotary encoders with
//  push buttons (EC11).
//
//  USER INTERFACE
//    E1 (fan encoder)
//      - rotate : fan speed 5..100 % in 5 % steps. While you rotate, the LED
//                 strip briefly turns into a "status bar" (see below).
//      - push   : fan off / on. The speed setting is kept while the fan is off.
//    E2 (LED encoder)
//      - rotate : LED brightness, from LED_MIN_PCT up to 100 %. It never turns
//                 the LEDs off by rotation; if the strip was switched off with
//                 a long press, rotating switches it back on.
//      - short push (< 2 s): next colour from the palette.
//      - long push  (>= 2 s): LED strip off / on.
//
//  STATUS BAR
//    When the fan speed is changed, the LED strip shows the speed for about
//    half a second, filling from the first LED to the last, using the LED
//    brightness that is currently set with E2 as the "full" level. With 8 LEDs,
//    100 % lights all 8, 50 % lights 4, and values in between light the last
//    LED partially (for example 57 % = 4 full LEDs + the 5th at ~56 %
//    brightness). Afterwards the strip returns to normal lighting.
//
//  WIRING (on the custom PCB)
//    E1: A = GP2,  B = GP3,  button = GP4
//    E2: A = GP5,  B = GP6,  button = GP7
//    Fan PWM  = GP9  (25 kHz, as required by the 4-wire PC fan standard)
//    LED data = GP10 (through a 330 ohm series resistor)
//    Fan power switch = GP11 (drives the Q2 gate -> Q1 high-side MOSFET)
//    Fan TACH = GP12 (2 pulses per revolution)
// =============================================================================

#include <Arduino.h>
#include <EEPROM.h>                 // emulated EEPROM in flash: keeps the settings
#include <Adafruit_NeoPixel.h>      // WS2812B LED driver (uses the RP2040 PIO)

// =============================================================================
//  1. SETTINGS  (safe to edit)
// =============================================================================

// ---- Pins (GPIO numbers) -----------------------------------------------------
constexpr uint8_t PIN_E1_A = 2, PIN_E1_B = 3, PIN_E1_SW = 4;   // fan encoder
constexpr uint8_t PIN_E2_A = 5, PIN_E2_B = 6, PIN_E2_SW = 7;   // LED encoder
constexpr uint8_t PIN_FAN_PWM = 9;    // PWM signal to the fan (speed)
constexpr uint8_t PIN_LED     = 10;   // WS2812B data line
constexpr uint8_t PIN_FAN_EN  = 11;   // switches the fan's +12 V on/off
constexpr uint8_t PIN_TACH    = 12;   // fan tachometer (speed feedback) input

// ---- LED strip ---------------------------------------------------------------
constexpr uint16_t NUM_LEDS       = 8;      // number of LEDs on the strip
constexpr float    LED_MAX_SCALE  = 0.70f;  // "100 %" really means 70 % of full
                                            // hardware brightness, to limit the
                                            // current drawn from the 5 V supply
constexpr uint8_t  LED_MIN_PCT    = 5;      // lowest brightness (never fully off
                                            // by rotating the encoder)
constexpr uint8_t  LED_STEP_PCT   = 5;      // brightness change per encoder click
constexpr uint32_t LED_REFRESH_MS = 50;     // the strip is re-sent this often; it
                                            // also ends the status bar on time and
                                            // recovers from any electrical glitch

// ---- Fan status bar ----------------------------------------------------------
constexpr uint32_t BAR_SHOW_MS = 500;       // how long the status bar stays visible
                                            // after the last encoder click

// ---- Fan ---------------------------------------------------------------------
constexpr uint8_t  FAN_MIN_PCT    = 5;      // lowest selectable fan speed
constexpr uint8_t  FAN_STEP_PCT   = 5;      // fan speed change per encoder click
constexpr uint32_t FAN_KICK_MS    = 300;    // length of the 100 % start-up "kick"
constexpr uint8_t  FAN_KICK_BELOW = 60;     // the kick is only needed when the target
                                            // speed is below this value; above it
                                            // the fan starts reliably by itself
constexpr uint8_t  TACH_PULSES_PER_REV = 2; // PC fans give 2 TACH pulses per turn

// ---- Encoders and buttons ----------------------------------------------------
constexpr uint8_t  ENC_STEPS_PER_DETENT = 4;  // quadrature states per mechanical
                                              // click (set to 2 if one click
                                              // counts as two steps)
constexpr uint32_t BTN_DEBOUNCE_MS = 35;      // contact bounce filter time
constexpr uint32_t LONG_PRESS_MS   = 2000;    // hold time that counts as "long"

// ---- Saving ------------------------------------------------------------------
constexpr uint32_t SAVE_DELAY_MS = 3000;      // settings are written to flash this
                                              // long after the LAST change (this
                                              // protects the flash from wear)

// =============================================================================
//  2. COLOURS  (the E2 short push steps through this list)
// =============================================================================
struct Rgb { uint8_t r, g, b; };      // one colour: red, green, blue (0..255)

const Rgb PALETTE[] = {
  {255, 147,  41},   // 0 warm white
  {255, 214, 170},   // 1 neutral white
  {201, 226, 255},   // 2 cool white
  {255,   0,   0},   // 3 red
  {  0, 255,   0},   // 4 green
  {  0,   0, 255},   // 5 blue
  {255,  80,   0},   // 6 amber
  {160,   0, 255},   // 7 purple
};
constexpr uint8_t NUM_COLORS = sizeof(PALETTE) / sizeof(PALETTE[0]);

// =============================================================================
//  3. STATE  (variables that change while the program runs)
// =============================================================================

// Settings stored in flash, so they survive power-off. "magic" marks the data
// as valid: if the flash content does not start with MAGIC (first start, or
// the struct layout changed), the defaults below are used instead.
struct Settings {
  uint32_t magic;
  uint8_t  fanPct;    // fan speed, FAN_MIN_PCT..100
  uint8_t  ledPct;    // LED brightness, LED_MIN_PCT..100
  uint8_t  colorIdx;  // index into PALETTE
  uint8_t  fanOn;     // 1 = fan was on
  uint8_t  ledOn;     // 1 = LED strip was on
};
constexpr uint32_t MAGIC = 0xF4A1C0DF;   // changed from the older version because
                                         // the struct has a new field (ledOn)
Settings cfg = {MAGIC, 50, 60, 0, 1, 1}; // defaults

// Fan state
bool     fanRunning = false;   // true while the fan is switched on
uint8_t  fanPct     = 50;      // selected speed in % (kept while the fan is off)
bool     kicking    = false;   // true during the 100 % start-up kick
uint32_t kickStart  = 0;       // millis() value when the kick started

// Status bar: while millis() < barUntil the strip shows the fan speed
uint32_t barUntil   = 0;

// Delayed saving
bool     dirty      = false;   // true = there are changes not yet saved
uint32_t lastChange = 0;       // millis() of the last change

// LED strip object (GRB colour order, 800 kHz data rate = WS2812B)
Adafruit_NeoPixel strip(NUM_LEDS, PIN_LED, NEO_GRB + NEO_KHZ800);

// Fan speed measurement: the interrupt counts TACH pulses, loop() converts
// the count into RPM once per second.
volatile uint32_t tachCount = 0;
void onTach() { tachCount++; }

// =============================================================================
//  4. ENCODER CLASS  (rotation + push button)
// =============================================================================

// Events returned by Encoder::button()
enum : uint8_t {
  BTN_NONE  = 0,   // nothing happened
  BTN_PRESS = 1,   // the button was JUST pressed down
  BTN_SHORT = 2,   // the button was released after a short push
  BTN_LONG  = 3    // the button has been held for LONG_PRESS_MS (reported once)
};

struct Encoder {
  uint8_t pa, pb, sw;           // pins: A output, B output, push button

  // Internal state of the rotation decoder
  uint8_t  state = 0;           // previous A/B pin levels (2 bits)
  int8_t   acc = 0;             // accumulated quadrature steps

  // Internal state of the button
  bool     swLast = false;      // last raw (unfiltered) button reading
  bool     swStable = false;    // debounced button state (true = pressed)
  uint32_t swChanged = 0;       // time of the last raw change
  uint32_t pressStart = 0;      // time the current push started
  bool     longFired = false;   // true once the long-push event was reported

  // Call once in setup(). The PCB has no external pull-ups, so the internal
  // ones are used; the encoder's common pin goes to GND, so "pressed" = LOW.
  void begin() {
    pinMode(pa, INPUT_PULLUP);
    pinMode(pb, INPUT_PULLUP);
    pinMode(sw, INPUT_PULLUP);
    state = (digitalRead(pa) << 1) | digitalRead(pb);
    swStable = swLast = !digitalRead(sw);
  }

  // Rotation. Call as often as possible (every loop() pass).
  // Returns +1 or -1 for one full mechanical click, otherwise 0.
  int8_t poll() {
    // Quadrature decoder table. The index is (previous state << 2) | new state.
    // Valid transitions give +1 or -1 (direction); contact bounce and invalid
    // transitions give 0 and are therefore ignored.
    static const int8_t T[16] = {0,-1,1,0,  1,0,0,-1,  -1,0,0,1,  0,1,-1,0};
    uint8_t n = (digitalRead(pa) << 1) | digitalRead(pb);
    acc += T[(state << 2) | n];
    state = n;
    // One mechanical click = ENC_STEPS_PER_DETENT quadrature steps.
    if (acc >=  ENC_STEPS_PER_DETENT) { acc = 0; return +1; }
    if (acc <= -ENC_STEPS_PER_DETENT) { acc = 0; return -1; }
    return 0;
  }

  // Push button with debouncing and short/long push detection.
  // Call exactly once per loop() pass. Returns one of the BTN_* events.
  uint8_t button() {
    bool raw = !digitalRead(sw);         // raw reading (true = pressed)
    uint32_t now = millis();

    // Any raw change restarts the debounce timer.
    if (raw != swLast) { swLast = raw; swChanged = now; }

    // The reading has been stable long enough and differs from the stored
    // state: this is a real press or release.
    if (now - swChanged > BTN_DEBOUNCE_MS && raw != swStable) {
      swStable = raw;
      if (swStable) {                    // button pressed down
        pressStart = now;
        longFired = false;
        return BTN_PRESS;
      }
      if (!longFired) return BTN_SHORT;  // released before the long-push time
      // (a release after a long push gives no further event)
    }

    // Still held down: report the long push once, when the time is reached.
    if (swStable && !longFired && now - pressStart >= LONG_PRESS_MS) {
      longFired = true;
      return BTN_LONG;
    }
    return BTN_NONE;
  }
};

Encoder e1{PIN_E1_A, PIN_E1_B, PIN_E1_SW};   // fan encoder
Encoder e2{PIN_E2_A, PIN_E2_B, PIN_E2_SW};   // LED encoder

// =============================================================================
//  5. FAN FUNCTIONS
// =============================================================================

// Set the fan PWM duty cycle, 0..100 %.
// The PWM range is 0..1000 (see setup()), so the percentage is multiplied by 10.
void setFanDuty(uint8_t pct) {
  analogWrite(PIN_FAN_PWM, (uint32_t)pct * 10);
}

// Switch the fan on. A fan can stall at very low PWM values, so when the
// selected speed is low, it first runs at 100 % for a short time (the "kick");
// loop() ends the kick after FAN_KICK_MS. At higher speeds no kick is needed.
void fanStart() {
  digitalWrite(PIN_FAN_EN, HIGH);        // +12 V to the fan (Q2 -> Q1 turn on)
  fanRunning = true;
  if (fanPct < FAN_KICK_BELOW) {
    kicking = true;
    kickStart = millis();
    setFanDuty(100);
  } else {
    kicking = false;
    setFanDuty(fanPct);
  }
}

// Switch the fan completely off: PWM 0 % and the +12 V is cut as well, so the
// fan stops fully and uses no power.
void fanStop() {
  fanRunning = false;
  kicking = false;
  setFanDuty(0);
  digitalWrite(PIN_FAN_EN, LOW);
}

// Remember that a setting changed; it will be saved after SAVE_DELAY_MS.
void markDirty() {
  dirty = true;
  lastChange = millis();
}

// =============================================================================
//  6. LED FUNCTIONS
// =============================================================================

// Returns colour c multiplied by the brightness factor k (0.0 .. 1.0),
// in the packed format used by the NeoPixel library.
uint32_t scaled(const Rgb &c, float k) {
  return strip.Color((uint8_t)(c.r * k), (uint8_t)(c.g * k), (uint8_t)(c.b * k));
}

// Draws the correct picture on the strip and sends it out. There are three
// possible pictures:
//   1. status bar  - while barUntil has not passed: shows the fan speed
//   2. normal light - colour and brightness chosen with E2
//   3. off          - after a long push on E2
void renderLeds() {
  const Rgb &c = PALETTE[cfg.colorIdx % NUM_COLORS];

  // (int32_t) cast keeps the time comparison correct when millis() wraps around.
  if ((int32_t)(barUntil - millis()) > 0) {
    // ---- 1. Status bar --------------------------------------------------
    // "level" is how many LEDs should light, as a fractional number.
    // Example: 57 % of 8 LEDs = 4.56 -> LEDs 0..3 full, LED 4 at 56 %,
    // the rest dark. For each LED, v = level - index clamped to 0..1.
    //
    // "Full" means the brightness currently chosen with E2 (cfg.ledPct), so the
    // bar is never brighter than the normal lighting. The partially lit LED is
    // dimmed relative to that brightness.
    float level = (fanPct / 100.0f) * NUM_LEDS;
    float base  = (cfg.ledPct / 100.0f) * LED_MAX_SCALE;   // the set brightness
    for (uint16_t i = 0; i < NUM_LEDS; i++) {
      float v = level - i;
      if (v < 0) v = 0;
      if (v > 1) v = 1;
      strip.setPixelColor(i, scaled(c, v * base));
    }
  } else if (cfg.ledOn) {
    // ---- 2. Normal lighting: all LEDs the same colour --------------------
    uint32_t col = scaled(c, (cfg.ledPct / 100.0f) * LED_MAX_SCALE);
    for (uint16_t i = 0; i < NUM_LEDS; i++) strip.setPixelColor(i, col);
  } else {
    // ---- 3. Off ----------------------------------------------------------
    for (uint16_t i = 0; i < NUM_LEDS; i++) strip.setPixelColor(i, 0);
  }
  strip.show();    // transmit the data to the strip
}

// =============================================================================
//  7. SAVING TO FLASH
// =============================================================================
void saveSettings() {
  cfg.magic  = MAGIC;                   // mark the data as valid
  cfg.fanPct = fanPct;                  // current fan speed
  cfg.fanOn  = fanRunning ? 1 : 0;      // was the fan on?
  EEPROM.put(0, cfg);                   // copy the struct into the RAM buffer
  EEPROM.commit();                      // really write it to flash
  dirty = false;
}

// =============================================================================
//  8. setup()  -  runs once at power-on
// =============================================================================
void setup() {
  Serial.begin(115200);                 // debug output (USB serial)

  // Fan power switch: start in the safe state (fan off).
  pinMode(PIN_FAN_EN, OUTPUT);
  digitalWrite(PIN_FAN_EN, LOW);

  // Fan PWM: 25 kHz is the standard for 4-wire PC fans. The range 0..1000
  // gives 0.1 % resolution.
  analogWriteFreq(25000);
  analogWriteRange(1000);
  pinMode(PIN_FAN_PWM, OUTPUT);
  setFanDuty(0);

  // TACH: the fan pulls the line low twice per revolution (open collector,
  // so the internal pull-up is needed). Count every falling edge.
  pinMode(PIN_TACH, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_TACH), onTach, FALLING);

  e1.begin();
  e2.begin();

  // Load the saved settings, but only if they look valid.
  EEPROM.begin(64);
  Settings s;
  EEPROM.get(0, s);
  if (s.magic == MAGIC &&
      s.fanPct >= FAN_MIN_PCT && s.fanPct <= 100 &&
      s.ledPct >= LED_MIN_PCT && s.ledPct <= 100) {
    cfg = s;
  }
  fanPct = cfg.fanPct;

  strip.begin();
  renderLeds();                         // show the restored LED setting

  // If the fan was on when the power was switched off, start it again.
  if (cfg.fanOn) fanStart();
}

// =============================================================================
//  9. loop()  -  repeats forever
// =============================================================================
void loop() {

  // ---------------------------------------------------------------------------
  //  A) Fan encoder (E1)
  // ---------------------------------------------------------------------------

  // Rotation: change the fan speed.
  int8_t d = e1.poll();                 // +1, -1 or 0
  if (d != 0) {
    int v = constrain((int)fanPct + d * FAN_STEP_PCT, (int)FAN_MIN_PCT, 100);
    if (v != fanPct) {
      fanPct = v;
      // Apply the new speed immediately, unless the start-up kick is running
      // (the kick ends later and then uses the new value).
      if (fanRunning && !kicking) setFanDuty(fanPct);
    }
    barUntil = millis() + BAR_SHOW_MS;  // (re)start the status bar timer
    renderLeds();                       // show the bar immediately
    markDirty();
  }

  // Push: fan off / on. The selected speed is kept.
  if (e1.button() == BTN_PRESS) {
    if (fanRunning) fanStop(); else fanStart();
    markDirty();
  }

  // End of the start-up kick: continue at the selected speed.
  if (kicking && millis() - kickStart >= FAN_KICK_MS) {
    kicking = false;
    setFanDuty(fanPct);
  }

  // ---------------------------------------------------------------------------
  //  B) LED encoder (E2)
  // ---------------------------------------------------------------------------

  // Rotation: change the brightness, but never below LED_MIN_PCT.
  d = e2.poll();
  if (d != 0) {
    cfg.ledOn = 1;                      // rotating also wakes a switched-off strip
    cfg.ledPct = constrain((int)cfg.ledPct + d * LED_STEP_PCT, (int)LED_MIN_PCT, 100);
    renderLeds();
    markDirty();
  }

  // Push button: short = next colour, long (2 s) = strip off / on.
  switch (e2.button()) {
    case BTN_SHORT:
      cfg.colorIdx = (cfg.colorIdx + 1) % NUM_COLORS;
      renderLeds();
      markDirty();
      break;
    case BTN_LONG:
      cfg.ledOn = cfg.ledOn ? 0 : 1;
      renderLeds();
      markDirty();
      break;
    default:
      break;
  }

  // ---------------------------------------------------------------------------
  //  C) Periodic LED refresh
  //     - ends the status bar on time (the strip switches back to normal light)
  //     - re-sends the data regularly, so a disturbed strip recovers by itself
  // ---------------------------------------------------------------------------
  static uint32_t lastShow = 0;
  if (millis() - lastShow >= LED_REFRESH_MS) {
    lastShow = millis();
    renderLeds();
  }

  // ---------------------------------------------------------------------------
  //  D) Fan RPM calculation and serial output, once per second
  // ---------------------------------------------------------------------------
  static uint32_t lastRpm = 0;
  if (millis() - lastRpm >= 1000) {
    uint32_t dt = millis() - lastRpm;   // elapsed time in ms
    lastRpm = millis();

    // Read and reset the pulse counter with interrupts disabled, so the
    // interrupt cannot change it halfway through.
    noInterrupts();
    uint32_t cnt = tachCount;
    tachCount = 0;
    interrupts();

    // RPM = pulses / pulses-per-revolution / time in minutes
    uint32_t rpm = (uint32_t)((uint64_t)cnt * 60000ULL / (dt * TACH_PULSES_PER_REV));

    Serial.printf("fan:%s %u%% rpm:%u  led:%s %u%% color:%u\n",
                  fanRunning ? "ON" : "OFF", (unsigned)fanPct, (unsigned)rpm,
                  cfg.ledOn ? "ON" : "OFF", (unsigned)cfg.ledPct, (unsigned)cfg.colorIdx);
  }

  // ---------------------------------------------------------------------------
  //  E) Delayed save to flash
  //     Not on every click (that would wear out the flash), only when the
  //     last change is SAVE_DELAY_MS old.
  // ---------------------------------------------------------------------------
  if (dirty && millis() - lastChange > SAVE_DELAY_MS) saveSettings();
}
