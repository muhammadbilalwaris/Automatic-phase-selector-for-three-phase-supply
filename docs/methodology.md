# PhasePilot: Technical Methodology

This document outlines the step-by-step methodology followed to design, implement, and validate the **PhasePilot** automatic phase selector system.

---

## 1. Study of Grid Anomalies
The development began by analyzing common power distribution system issues:
- **Phase Loss**: Caused by blown distribution fuses, tree branch impacts on overhead lines, or transformer faults.
- **Under-Voltage (Sags)**: Caused by excessive loading on a specific phase or high impedance line runs.
- **Over-Voltage (Swells)**: Caused by load shedding, neutral line disconnection, or lightning surges.
- **Relay Arc Wear**: Inductive switching causes electrical arcing across relay contacts, requiring a transfer dead-time.

---

## 2. Defining Safe Voltage Thresholds
We established standard single-phase protection limits based on European/IEEE supply standards:
- **Nominal Line Voltage**: $230\text{V AC}$
- **Operating Window**: $180\text{V AC}$ to $250\text{V AC}$ ($+8.7\%$, $-21.7\%$)
- **Hysteresis Bandwidth**: $10\text{V}$ for under-voltage recovery ($190\text{V}$) and $5\text{V}$ for over-voltage recovery ($245\text{V}$). This prevents relay chattering.

---

## 3. Voltage Sensing Design
To safely measure mains voltage, we selected **Isolated Voltage Sensing**:
- **Option 1 (Chosen)**: **ZMPT101B Active AC Voltage Sensors**. They contain a micro-precision voltage transformer and an op-amp conditioning circuit.
- **Isolation Rating**: $3000\text{V}$ isolation boundary between the high-voltage primary coil and the low-voltage secondary coil.
- **Output Formula**:
  $$V_{out}(t) = 1.65\text{V} + G \cdot V_{in}(t)$$
  Where $G$ is the sensor gain, and $1.65\text{V}$ is the DC bias offset for unilateral ADC compatibility.

---

## 4. Signal Interfacing and Sampling (ESP32)
The ESP32 reads the $V_{out}(t)$ signal via 12-bit ADC pins. Since AC mains voltage is a sine wave alternating at 50Hz ($T = 20\text{ms}$), we sample the waveforms rapidly over a full cycle:
- **Sampling Frequency ($f_s$)**: $\approx 25\text{kHz}$ (500 samples per cycle).
- **RMS Calculation Formula**:
  $$V_{rms\_adc} = \sqrt{\frac{1}{N}\sum_{i=1}^{N} (ADC_i - 2048)^2}$$
- **AC Voltage Estimation**:
  $$V_{ac} = V_{rms\_adc} \times K_{cal}$$
  Where $K_{cal}$ is the system calibration constant ($0.585$).

---

## 5. Software Interlocking and Safety Delay
To prevent cross-phase connections (which cause high-energy short circuits), the switching logic implements software interlocking and dead-time:
1. Turn OFF all three relay control pins.
2. Wait for `SWITCH_DELAY_SECONDS` ($2.0\text{ seconds}$) for any arcing on the previous relay contacts to extinguish.
3. Turn ON the selected relay pin.

---

## 6. Verification and Validation Steps
The verification plan is executed in three stages:

### Stage 1: Logical Simulation
- Run the Python-based terminal simulator (`src/main.py`) to verify priority selection, best-voltage selection, hysteresis boundaries, and CSV event logging.
- Execute unit test suites (`pytest`) to validate boundary edge cases.

### Stage 2: Hardware Bench Simulation
- Assemble the ESP32 breadboard using three potentiometers (simulating inputs) and three LEDs (simulating relays).
- Verify that only one LED is lit at a time, and a 2-second dead-time delay occurs during state transitions.

### Stage 3: Isolated AC Bench Test
- Connect ZMPT101B inputs to an adjustable auto-transformer (Variac) supplying low-voltage AC ($0-24\text{V}$).
- Calibrate the RMS calculations and verify the switching thresholds.
