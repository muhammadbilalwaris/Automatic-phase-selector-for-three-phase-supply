# PhasePilot: System Block Diagram

This document illustrates and explains the functional blocks of the **PhasePilot** automatic phase selector system.

---

## 1. System Block Diagram

```mermaid
graph TD
    subgraph Grid["Three-Phase Utility Power Grid"]
        R["Phase R (L1)"]
        Y["Phase Y (L2)"]
        B["Phase B (L3)"]
        N["Neutral (N)"]
    end

    subgraph Sensing["Isolated Voltage Sensing Stage"]
        SensR["Isolated Voltage Sensor R (ZMPT101B)"]
        SensY["Isolated Voltage Sensor Y (ZMPT101B)"]
        SensB["Isolated Voltage Sensor B (ZMPT101B)"]
    end

    subgraph Controller["Microcontroller Control Unit (ESP32)"]
        ADC["ADC Input Channels"]
        Health["Phase Health Detection Logic"]
        Select["Phase Selection Algorithm"]
        DriverOut["Safe Switching Output Drivers"]
    end

    subgraph Indicators["Displays & Alarms"]
        Disp["Serial Monitor Dashboard / LCD"]
        Buzz["Alarm Buzzer"]
    end

    subgraph Actuators["Load Switching Actuators"]
        Driver["Relay / Contactor Driver Circuit"]
        Relays["Interlocked Relays / Contactors"]
    end

    subgraph Output["Output Distribution"]
        Load["Single-Phase Load"]
    end

    %% Electrical Connections
    R --> SensR
    Y --> SensY
    B --> SensB
    R --> Relays
    Y --> Relays
    B --> Relays
    N --> Load

    %% Signal Connections
    SensR --> ADC
    SensY --> ADC
    SensB --> ADC
    ADC --> Health
    Health --> Select
    Select --> DriverOut

    %% Control Output Connections
    DriverOut --> Driver
    DriverOut --> Disp
    DriverOut --> Buzz
    Driver --> Relays
    Relays --> Load
```

---

## 2. Description of System Blocks

### A. Three-Phase Utility Power Grid
Provides three phase inputs (Red, Yellow, Blue) sharing a common Neutral wire. Each line has a nominal AC voltage of $230\text{V}$ relative to Neutral, and $400\text{V}$ relative to other phases.

### B. Isolated Voltage Sensing Stage
- Contains three isolated sensors (one for each phase).
- **ZMPT101B** modules step down the high voltage and provide an optocoupler/transformer-isolated analog sine wave output (0V-3.3V) centered around 1.65V DC offset.
- Ensures the high-voltage AC utility grid is completely isolated from the low-voltage electronics.

### C. Microcontroller Control Unit (ESP32)
- **ADC Input Channels**: Convert the analog output signals from the ZMPT101B modules into digitized numbers.
- **Phase Health Detection**: Analyzes the digitized signal over a full AC cycle (20ms) to calculate the RMS voltage. It classifies each phase using hysteresis limits.
- **Phase Selection Algorithm**: Decides which phase to use based on the user-selected mode (Priority Mode or Best-Voltage Mode) and enforces the safe switching delay.

### D. Displays & Alarms
- **Serial Monitor**: Outputs formatting logs showing the phase status and active lines.
- **Buzzer**: Sounds an intermittent beep if a phase goes into an under-voltage, over-voltage, or phase-loss fault condition.

### E. Load Switching Actuators
- **Relay Driver Circuit**: Uses transistors (or optocoupler-isolated driver ICs) to amplify the low-current ESP32 GPIO output signals to drive relay coils.
- **Interlocked Relays/Contactors**: High-current switches that route the active phase line to the load. These are interlocked in hardware to prevent short-circuiting two phases together.

### F. Output Distribution
Delivers the selected healthy phase line (along with the neutral line) to power the single-phase load.
