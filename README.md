# PhasePilot: Automatic Phase Selector for Three-Phase Supply

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](requirements.txt)
[![Build Status](https://img.shields.io/badge/tests-passing-brightgreen.svg)](#running-tests)

**PhasePilot** is an automatic phase selector system designed for single-phase loads powered from a three-phase AC supply grid. It continuously monitors the voltage of Phase R, Phase Y, and Phase B through isolated sensing interfaces, detects faults (such as under-voltage, over-voltage, or phase loss), and automatically switches the load to the healthiest available phase using interlocked safety logic.

---

> [!CAUTION]
> **SAFETY WARNING: AC MAINS VOLTAGE**
> - This project interfaces with 230V/400V AC power, which can cause severe injury, electrical burns, and fatal shocks.
> - High-voltage work must be performed by qualified, certified personnel only.
> - Always use step-down transformers or certified isolated voltage sensors (e.g., ZMPT101B) to isolate the low-voltage microcontroller.
> - Standard software controls must be accompanied by **physical electrical interlocking** on the contactors to prevent catastrophic short circuits.
> - **Test first on your workbench using low-voltage DC signals (potentiometers) as described in this repository!**

---

## How It Works

```
[ Three-Phase Utility Grid ]
         │
         ▼
[ Isolated Voltage Sensors (ZMPT101B) ]
         │ (Analog Outputs 0-3.3V)
         ▼
[ ESP32 Controller (RMS Math & Selection Logic) ]
         │ (Switching Command)
         ▼
[ Interlocked Contactor / Relay Drivers ]
         │
         ▼
[ Connected Single-Phase Load ]
```

1. **Measurement**: The controller samples the AC waveforms from each phase and calculates the Root-Mean-Square (RMS) voltages.
2. **Classification**: Phase voltages are continuously compared against safe operating thresholds (180V - 250V AC) with hysteresis bands to avoid relay chattering.
3. **Selection Logic**: If the active phase fails, the controller disconnects the load, wait for a safe 2.0-second transfer dead-time, and selects a new healthy phase:
   - **Priority Mode**: Prefers R $\rightarrow$ Y $\rightarrow$ B.
   - **Best-Voltage Mode**: Prefers the phase closest to nominal 230V.
4. **Physical Routing**: Relays or contactors route the selected phase to the load. Hardware interlocking prevents multiple relays from closing at the same time.

---

## Features

- **Three-Phase Real-time Monitoring**: Measures voltages on R, Y, and B phases.
- **Fault Diagnostics**: Detects phase failures, under-voltage (sag), over-voltage (swell), and fluctuations.
- **Relay Interlocking Logic**: Multi-relay activations are prevented in software and hardware.
- **Arc Suppression Dead-Time**: Enforces a 2-second delay during transfers.
- **Hysteresis Recovery**: Prevents switching chatter near threshold limits.
- **Dual Algorithm Modes**: Priority mode and Best-Voltage mode.
- **Interactive Python Simulator**: Enables full testing of all fault scenarios in the terminal without hardware.
- **ESP32 Arduino Firmware**: Complete, ready-to-compile non-blocking code.
- **Event Logging**: Automatically records voltage, statuses, and transitions to a CSV file.
- **Safety Documentation**: Extensive connection guides, block diagrams, and flowchart methodology.

---

## Hardware Requirements

- **Microcontroller**: ESP32 (NodeMCU or DevKit)
- **Voltage Sensors**: 3x ZMPT101B Isolated AC Voltage Sensor Modules (or step-down transformers with rectifiers)
- **Switching Actuators**: 3x Optocoupler-isolated Relays or AC Contactors (rated for load current)
- **Circuit Protection**: 3-pole MCB (Input), 1-pole MCB (Output), and 500mA fast-acting fuses
- **Indicators & Alarms**: Active phase LEDs, fault LED, and a 5V active buzzer
- **Control Interface**: SPST switch (Auto/Manual selection)

---

## Software Requirements

- **Firmware Development**: [Arduino IDE](https://www.arduino.cc/en/software) (with ESP32 board package installed)
- **Simulation Environment**: Python 3.10+
- **Python Libraries**: Listed in [requirements.txt](requirements.txt) (`pytest`, `pandas`, `matplotlib`)

---

## Installation & Simulation Quickstart

### 1. Clone the Repository
```bash
git clone https://github.com/muhammadbilalwaris/Automatic-phase-selector-for-three-phase-supply.git
cd Automatic-phase-selector-for-three-phase-supply
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Python Simulator
Launch the interactive terminal dashboard:
```bash
python src/main.py
```
You can select grid scenarios (e.g. Phase R Fail, Under-voltage, Unstable Grid) and watch the selection logic transfer the load, enforce dead-time, and write logs.

---

## Running Tests

Run the test suite using `pytest` to verify the logic and logging system:
```bash
pytest -v
```

---

## Firmware Upload Guide

1. Open the [esp32_phasepilot.ino](firmware/esp32_phasepilot/esp32_phasepilot.ino) file in the Arduino IDE.
2. Set up the ESP32 board library: Go to **Preferences**, add the Espressif Board URL, and install the `esp32` package.
3. Select your board (e.g., `ESP32 Dev Module`) and COM port under **Tools**.
4. Click **Verify** to compile, then click **Upload** to program the ESP32.
5. Refer to [firmware/README.md](firmware/README.md) for detailed schematics and wiring connections.

---

## Simulation Scenarios

When you run the simulator, you can select from the following test cases:
1. **All Phases Normal**: Stable grid voltages at 230V.
2. **Phase R Failure**: Phase R drops to 0V. The system safely switches the load to Phase Y.
3. **Phase Y Under-Voltage**: Phase Y drops to 165V (fault). The system transfers to Phase R (or B).
4. **Phase B Over-Voltage**: Phase B swells to 260V (fault).
5. **All Phases Unhealthy**: All phases are outside safe limits. The system shuts down the relays to protect the load.
6. **Unstable Grid Supply**: Swings voltages above and below limit boundaries. Tests hysteresis recovery delays.
7. **Random Grid Faults**: Generates random fluctuations and dropouts for robustness testing.

---

## Project Structure

```text
phasepilot/
│
├── README.md                 # Primary documentation and quickstart
├── LICENSE                   # MIT License
├── requirements.txt          # Python dependencies
├── .gitignore                # Git file filters
│
├── firmware/
│   ├── esp32_phasepilot/
│   │   └── esp32_phasepilot.ino   # ESP32 control firmware
│   └── README.md             # Firmware pinouts and compile instructions
│
├── src/
│   ├── config.py             # Voltage thresholds and system timers
│   ├── phase_logic.py        # Hysteresis and priority selection math
│   ├── simulator.py          # Grid fault scenario generators
│   ├── event_logger.py       # CSV log file writer
│   └── main.py               # Interactive CLI dashboard
│
├── data/
│   └── sample_phase_log.csv  # Pre-populated event log csv
│
├── docs/
│   ├── block_diagram.md      # Detailed hardware block diagram
│   ├── flowchart.md          # State-machine logic flow
│   ├── methodology.md        # Technical calculations and steps
│   ├── safety_notes.md       # High-voltage precautions and warnings
│   ├── circuit_connections.md # Wiring guides for bench and mains
│   └── phase_selection_logic.md # Mathematical limits and hysteresis theory
│
├── diagrams/
│   └── system_architecture.txt  # ASCII hardware layout diagram
│
└── tests/
    ├── test_phase_logic.py   # Unit tests for phase selection logic
    └── test_event_logger.py  # Unit tests for logging
```

---

## Future Improvements

- **Liquid Crystal Display (LCD)**: Interface an I2C 16x2 LCD or SSD1306 OLED for physical status displays.
- **Web Dashboard**: Host a local web page on the ESP32 via Wi-Fi for remote diagnostic plots.
- **IoT Cloud Alerts**: Send email or mobile push notifications (Blynk, Telegram Bot) when grid faults occur.
- **Neutral Loss Detection**: Add voltage measurement between Neutral and Ground to detect neutral wire failures.
- **Current & Load Protection**: Integrate current sensor modules (e.g., ACS712) to disconnect the load in case of short circuits or over-current faults.
- **PCB Design**: Design a custom double-layer PCB with trace spacing suited for high-voltage isolation.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
