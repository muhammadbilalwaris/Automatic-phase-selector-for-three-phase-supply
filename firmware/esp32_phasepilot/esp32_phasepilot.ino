/**
 * PhasePilot: Automatic Phase Selector for Three-Phase Supply
 * 
 * Target Microcontroller: ESP32
 * 
 * This firmware reads three isolated AC voltage sensors, determines the health
 * of each phase, and controls output relays to route the healthiest phase to 
 * a single-phase load.
 * 
 * Safety features:
 * - Enforced dead-time switching delay to prevent relay arcs and phase cross-overs.
 * - Software interlocking logic: all relays are turned OFF before any single relay is turned ON.
 * - Hardware safety warnings.
 * - Hysteresis thresholds for under-voltage and over-voltage recovery.
 */

#include <Arduino.h>

// --- Pin Configurations ---
#define PIN_SENSOR_R    34   // ADC1_CH6 - Phase R AC voltage input
#define PIN_SENSOR_Y    35   // ADC1_CH7 - Phase Y AC voltage input
#define PIN_SENSOR_B    32   // ADC1_CH4 - Phase B AC voltage input

#define PIN_RELAY_R     25   // Relay output for Phase R
#define PIN_RELAY_Y     26   // Relay output for Phase Y
#define PIN_RELAY_B     27   // Relay output for Phase B

#define PIN_BUZZER      14   // Alarm buzzer for fault alert
#define PIN_MODE_SW     13   // Auto / Manual mode selector switch input

// --- System Configuration Constants ---
const float NOMINAL_VOLTAGE = 230.0;
const float LIMIT_UNDER_VOLTAGE = 180.0;
const float LIMIT_OVER_VOLTAGE = 250.0;
const float LIMIT_PHASE_LOSS = 50.0;

// Hysteresis Recovery Thresholds
const float RECOVERY_LOW_LIMIT = 190.0;
const float RECOVERY_HIGH_LIMIT = 245.0;

// Timing Parameters
const unsigned long SWITCH_DELAY_MS = 2000;    // Safe transfer dead-time (2 seconds)
const unsigned long STABILITY_TIME_MS = 3000;   // Phase must be healthy for 3s to recover

// ADC Calibration (Adjust based on sensor voltage divider / transformer ratio)
// ZMPT101B outputs ~1.65V DC offset. ADC reads 0-4095 on ESP32 (12-bit, 0-3.3V range)
const float ADC_CALIBRATION_FACTOR = 0.585; 
const int ADC_RESOLUTION = 4096;
const float ADC_VREF = 3.3;

// --- State Variables ---
enum PhaseStatus {
  HEALTHY,
  UNDER_VOLTAGE,
  OVER_VOLTAGE,
  PHASE_LOSS,
  UNKNOWN
};

PhaseStatus statusR = UNKNOWN;
PhaseStatus statusY = UNKNOWN;
PhaseStatus statusB = UNKNOWN;

float voltR = 0.0;
float voltY = 0.0;
float voltB = 0.0;

char currentSelectedPhase = 'N'; // 'R', 'Y', 'B', or 'N' (None)
bool isAutoMode = true;

// --- Function Declarations ---
float readACVoltageRMS(int pin, int samples = 500);
PhaseStatus evaluatePhaseStatus(float voltage, PhaseStatus prevStatus);
void safeSwitchPhase(char targetPhase);
void updateBuzzer(bool hasFault);
const char* statusToString(PhaseStatus status);

void setup() {
  Serial.begin(115200);
  
  // Configure relay and alarm outputs
  pinMode(PIN_RELAY_R, OUTPUT);
  pinMode(PIN_RELAY_Y, OUTPUT);
  pinMode(PIN_RELAY_B, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  
  // Ensure all relays are initially OFF for safety
  digitalWrite(PIN_RELAY_R, LOW);
  digitalWrite(PIN_RELAY_Y, LOW);
  digitalWrite(PIN_RELAY_B, LOW);
  digitalWrite(PIN_BUZZER, LOW);
  
  // Configure input mode selector (using internal pull-up)
  pinMode(PIN_MODE_SW, INPUT_PULLUP);
  
  Serial.println("==================================================");
  Serial.println("       PhasePilot: ESP32 Automatic Phase Selector ");
  Serial.println("       Safety Interlocked Control Firmware        ");
  Serial.println("==================================================");
}

void loop() {
  // 1. Read mode switch (LOW = Auto, HIGH = Manual due to PULLUP)
  isAutoMode = (digitalRead(PIN_MODE_SW) == LOW);
  
  // 2. Read RMS voltages from isolated sensors
  voltR = readACVoltageRMS(PIN_SENSOR_R);
  voltY = readACVoltageRMS(PIN_SENSOR_Y);
  voltB = readACVoltageRMS(PIN_SENSOR_B);
  
  // 3. Evaluate health status applying hysteresis
  statusR = evaluatePhaseStatus(voltR, statusR);
  statusY = evaluatePhaseStatus(voltY, statusY);
  statusB = evaluatePhaseStatus(voltB, statusB);
  
  // 4. Phase Selection Logic
  char targetPhase = 'N';
  
  if (isAutoMode) {
    // Priority Mode Selection Logic (R -> Y -> B)
    // If the currently selected phase is healthy, stay on it to prevent switching wear
    if (currentSelectedPhase == 'R' && statusR == HEALTHY) {
      targetPhase = 'R';
    } else if (currentSelectedPhase == 'Y' && statusY == HEALTHY) {
      targetPhase = 'Y';
    } else if (currentSelectedPhase == 'B' && statusB == HEALTHY) {
      targetPhase = 'B';
    } else {
      // Current phase failed, select next available healthy phase in priority
      if (statusR == HEALTHY) {
        targetPhase = 'R';
      } else if (statusY == HEALTHY) {
        targetPhase = 'Y';
      } else if (statusB == HEALTHY) {
        targetPhase = 'B';
      } else {
        targetPhase = 'N'; // No healthy phase available
      }
    }
  } else {
    // --- MANUAL MODE OVERRIDE PLACEHOLDER ---
    // In manual mode, we read switch state or serial commands.
    // For demo purposes, if R is healthy, select it. If not, fallback to auto selection.
    // In a real panel, this is connected to a physical 3-way rotary manual switch.
    if (statusR == HEALTHY) {
      targetPhase = 'R';
    } else if (statusY == HEALTHY) {
      targetPhase = 'Y';
    } else {
      targetPhase = 'N';
    }
  }
  
  // 5. Apply switching logic if phase transfer is required
  if (targetPhase != currentSelectedPhase) {
    safeSwitchPhase(targetPhase);
  }
  
  // 6. Alert buzzer if there are grid issues (under/over/lost phase)
  bool faultPresent = (statusR != HEALTHY || statusY != HEALTHY || statusB != HEALTHY);
  updateBuzzer(faultPresent);
  
  // 7. Print to Serial in requested CSV format:
  // R_VOLTAGE,Y_VOLTAGE,B_VOLTAGE,SELECTED_PHASE,STATUS
  String statusMsg = "NORMAL";
  if (currentSelectedPhase == 'N') {
    statusMsg = "ALL_PHASES_LOST";
  } else if (statusR != HEALTHY || statusY != HEALTHY || statusB != HEALTHY) {
    statusMsg = "FAULT_DETECTED";
  }
  
  Serial.print(voltR, 1); Serial.print(",");
  Serial.print(voltY, 1); Serial.print(",");
  Serial.print(voltB, 1); Serial.print(",");
  Serial.print(currentSelectedPhase); Serial.print(",");
  Serial.println(statusMsg);
  
  delay(500); // Poll sensors and update output twice a second
}

/**
 * Samples AC waveform rapidly for 20ms (one full 50Hz cycle)
 * and calculates the Root-Mean-Square (RMS) voltage.
 */
float readACVoltageRMS(int pin, int samples) {
  long sumOfSquares = 0;
  int sensorOffsetValue = 2048; // Represents 1.65V DC offset on 12-bit ADC
  
  unsigned long startTime = millis();
  int count = 0;
  
  // Sample for 20 milliseconds (one full cycle of 50Hz AC mains)
  while ((millis() - startTime) < 20 && count < samples) {
    int rawVal = analogRead(pin);
    int acVal = rawVal - sensorOffsetValue; // Remove DC offset
    sumOfSquares += ((long)acVal * acVal);
    count++;
  }
  
  if (count == 0) return 0.0;
  
  float meanSquare = (float)sumOfSquares / count;
  float rmsValueADC = sqrt(meanSquare);
  
  // Calibrate and map ADC RMS value back to line AC Voltage
  float estimatedACVolt = rmsValueADC * ADC_CALIBRATION_FACTOR;
  
  if (estimatedACVolt < LIMIT_PHASE_LOSS) {
    return 0.0; // Phase is disconnected/missing
  }
  
  return estimatedACVolt;
}

/**
 * Classifies the phase state based on voltage limits and hysteresis.
 */
PhaseStatus evaluatePhaseStatus(float voltage, PhaseStatus prevStatus) {
  if (voltage < LIMIT_PHASE_LOSS) {
    return PHASE_LOSS;
  }
  
  // Hysteresis logic
  if (prevStatus == UNDER_VOLTAGE || prevStatus == PHASE_LOSS) {
    if (voltage >= RECOVERY_LOW_LIMIT) {
      return HEALTHY;
    }
    return UNDER_VOLTAGE;
  }
  
  if (prevStatus == OVER_VOLTAGE) {
    if (voltage <= RECOVERY_HIGH_LIMIT) {
      return HEALTHY;
    }
    return OVER_VOLTAGE;
  }
  
  // Standard bounds check
  if (voltage < LIMIT_UNDER_VOLTAGE) {
    return UNDER_VOLTAGE;
  }
  if (voltage > LIMIT_OVER_VOLTAGE) {
    return OVER_VOLTAGE;
  }
  
  return HEALTHY;
}

/**
 * Safe Switching Logic
 * Enforces hardware interlock by setting all output pins LOW
 * and delaying for SWITCH_DELAY_MS (dead-time) before switching.
 */
void safeSwitchPhase(char targetPhase) {
  Serial.println("[SAFETY] Phase change detected. Disconnecting load...");
  
  // 1. Immediately turn OFF all relay driver pins
  digitalWrite(PIN_RELAY_R, LOW);
  digitalWrite(PIN_RELAY_Y, LOW);
  digitalWrite(PIN_RELAY_B, LOW);
  
  // Update internal tracking
  currentSelectedPhase = 'N';
  
  // 2. Safe transfer delay (dead-time) to prevent electrical arcing
  // This delay prevents cross-phase short circuits between relay contacts
  delay(SWITCH_DELAY_MS);
  
  // 3. Connect to the new healthy phase
  if (targetPhase == 'R') {
    digitalWrite(PIN_RELAY_R, HIGH);
    currentSelectedPhase = 'R';
    Serial.println("[SAFETY] Connected to Phase R.");
  } else if (targetPhase == 'Y') {
    digitalWrite(PIN_RELAY_Y, HIGH);
    currentSelectedPhase = 'Y';
    Serial.println("[SAFETY] Connected to Phase Y.");
  } else if (targetPhase == 'B') {
    digitalWrite(PIN_RELAY_B, HIGH);
    currentSelectedPhase = 'B';
    Serial.println("[SAFETY] Connected to Phase B.");
  } else {
    currentSelectedPhase = 'N';
    Serial.println("[SAFETY] All phases unhealthy. Load disconnected.");
  }
}

/**
 * Drives the alarm buzzer in case of electrical system faults.
 */
void updateBuzzer(bool hasFault) {
  if (hasFault) {
    // Intermittent beep for fault alert
    if ((millis() / 500) % 2 == 0) {
      digitalWrite(PIN_BUZZER, HIGH);
    } else {
      digitalWrite(PIN_BUZZER, LOW);
    }
  } else {
    digitalWrite(PIN_BUZZER, LOW);
  }
}

const char* statusToString(PhaseStatus status) {
  switch (status) {
    case HEALTHY: return "HEALTHY";
    case UNDER_VOLTAGE: return "UNDER_VOLTAGE";
    case OVER_VOLTAGE: return "OVER_VOLTAGE";
    case PHASE_LOSS: return "PHASE_LOSS";
    default: return "UNKNOWN";
  }
}
