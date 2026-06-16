# PhasePilot: Circuit Connections and Wiring Guide

This document defines the wiring layout for PhasePilot. It covers two configurations:
1. **Low-Voltage Simulation Board** (Safe for testing and student demonstrations)
2. **AC Mains Isolation Board** (Requires licensed professional assembly)

---

## 1. Low-Voltage Bench Simulation Wiring

This configuration allows testing all software functions using potentiometers as variable voltage inputs and LEDs as phase indicators.

```
                            ESP32 DEV MODULE
                     ┌───────────────────────────┐
                     │                           │
  [3.3V Out] --------│ V5/3V3                    │
  [GND] -------------│ GND                       │
                     │                           │
  [Pot R (Wiper)] ---│ GPIO 34 (ADC1_CH6)        │
  [Pot Y (Wiper)] ---│ GPIO 35 (ADC1_CH7)        │
  [Pot B (Wiper)] ---│ GPIO 32 (ADC1_CH4)        │
                     │                           │
  [LED R (Anode)] <--│ GPIO 25                   │
  [LED Y (Anode)] <--│ GPIO 26                   │
  [LED B (Anode)] <--│ GPIO 27                   │
                     │                           │
  [Buzzer (+)] ------│ GPIO 14                   │
  [Mode Switch] -----│ GPIO 13                   │
                     └───────────────────────────┘
```

### Simulation Pin Connection Table

| From Component | Pin Name | To ESP32 Pin | Description |
| :--- | :--- | :--- | :--- |
| **Potentiometer R** | Wiper (Middle Pin) | `GPIO 34` | Simulates R Phase Voltage |
| **Potentiometer Y** | Wiper (Middle Pin) | `GPIO 35` | Simulates Y Phase Voltage |
| **Potentiometer B** | Wiper (Middle Pin) | `GPIO 32` | Simulates B Phase Voltage |
| **All Potentiometers** | Left Pin | `GND` | Ground reference |
| **All Potentiometers** | Right Pin | `3V3` | DC Supply voltage |
| **Red LED R** | Anode (via 330Ω) | `GPIO 25` | Lights up when Phase R is selected |
| **Yellow LED Y** | Anode (via 330Ω) | `GPIO 26` | Lights up when Phase Y is selected |
| **Blue LED B** | Anode (via 330Ω) | `GPIO 27` | Lights up when Phase B is selected |
| **Buzzer** | VCC (+) | `GPIO 14` | Buzzes during fault (Under/Over/Loss) |
| **SPST Switch** | Pin 1 | `GPIO 13` | Toggle Auto (ON/GND) / Manual (OFF/Open) |
| **SPST Switch** | Pin 2 | `GND` | Reference ground for switch |

---

## 2. High-Voltage Hardware Wiring (Industrial Grade)

> [!WARNING]
> This schematic involves lethal 230V/400V AC power. Fuses, contactors, and interlocking auxiliary lines must be utilized exactly as depicted below.

### Hardware Architecture Overview

```
                      +-------------------+
                      |   3-Phase Grid    |
                      |   (R, Y, B, N)    |
                      +---+---+---+---+---+
                          |   |   |   |
      +-------------------+   |   |   +-----------------------+
      |                       |   |                           |
      v                       v   v                           v
+-----+----+             +----+---+---+                 +-----+-----+
| ZMPT101B |             | Contactors |                 | Mains N   |
| Sensors  |             | (R, Y, B)  |                 | Busbar    |
+-----+----+             +----+---+---+                 +-----+-----+
      |                       |   |                           |
      v (Analog Signals)      |   v (Interlocked Outputs)     |
+-----+----+                  | +-+-------------------------+ |
| ESP32    +--------------------| Output Phase Line (L)     | |
| MCU      | (Relay Outputs)  | +---------------------------+ |
+----------+                  |                               |
                              v                               v
                        +-----+-------------------------------+-----+
                        |          Single-Phase Load Output         |
                        +───────────────────────────────────────────+
```

### Full Pin Connection Table for ZMPT101B & Relays

| Sensor / Module | Pin Name | Connection | Notes |
| :--- | :--- | :--- | :--- |
| **ZMPT101B (R)** | `VCC` | `5V` | ESP32 or external 5V |
| | `GND` | `GND` | Ground reference |
| | `OUT` | `GPIO 34` | Analog AC input for R Phase |
| **ZMPT101B (Y)** | `VCC` | `5V` | ESP32 or external 5V |
| | `GND` | `GND` | Ground reference |
| | `OUT` | `GPIO 35` | Analog AC input for Y Phase |
| **ZMPT101B (B)** | `VCC` | `5V` | ESP32 or external 5V |
| | `GND` | `GND` | Ground reference |
| | `OUT` | `GPIO 32` | Analog AC input for B Phase |
| **Relay Driver** | `IN1` | `GPIO 25` | Connects Phase R to load |
| | `IN2` | `GPIO 26` | Connects Phase Y to load |
| | `IN3` | `GPIO 27` | Connects Phase B to load |
| | `VCC` | `5V` | Relay module supply |
| | `GND` | `GND` | Relay module ground |

### Safety Interlocking (Electrical Hard-wiring)

To prevent short circuits in case of microcontroller failure (e.g. if the MCU crashes and turns all outputs HIGH), the contactors must be wired with electrical cross-interlocking.

Connect the coil of each contactor through the **Normally Closed (NC) auxiliary contacts** of the other two contactors.

For example:
- **Contactor R Coil** is powered through `Contactor Y (NC)` AND `Contactor B (NC)`.
- **Contactor Y Coil** is powered through `Contactor R (NC)` AND `Contactor B (NC)`.
- **Contactor B Coil** is powered through `Contactor R (NC)` AND `Contactor Y (NC)`.

This guarantees that energizing one contactor physically breaks the supply lines of the other two, rendering a phase-to-phase short circuit physically impossible.
