# PhasePilot: Control Loop Flowchart

This document details the step-by-step logic path followed by the **PhasePilot** controller during each polling cycle.

---

## 1. System Logic Flowchart

```mermaid
flowchart TD
    Start([Start]) --> Init[Initialize GPIOs, Serial, & Relays]
    Init --> ReadVolt[Read Phase Voltages R, Y, B]
    ReadVolt --> Classify[Classify Phase States & Apply Hysteresis]
    
    Classify --> CheckCurrent{Is Current Phase Healthy?}
    
    CheckCurrent -- Yes --> KeepPhase[Keep Current Phase Connected]
    KeepPhase --> LogState[Log Current Status to Serial/CSV]
    
    CheckCurrent -- No --> OpenRelays[Turn OFF All Relay Control Pins]
    OpenRelays --> Disconnect[Set State: LOAD DISCONNECTED]
    Disconnect --> DeadTime[Wait 2-Second Dead-time Transfer Delay]
    
    DeadTime --> FindHealthy{Is Any Other Phase Healthy?}
    
    FindHealthy -- Yes --> SelectPhase[Select Best Healthy Phase]
    SelectPhase --> CloseRelay[Turn ON Selected Relay Pin]
    CloseRelay --> LogState
    
    FindHealthy -- No --> KeepDisconnected[Keep All Relays OFF]
    KeepDisconnected --> LogState
    
    LogState --> DelayPoll[Delay Polling Interval 500ms]
    DelayPoll --> ReadVolt
```

---

## 2. Explanation of Flowchart Stages

### 1. Initialization (`Start` $\rightarrow$ `Initialize`)
Upon power-up, the ESP32 configures the ADC pins for sensing, configures the output driver pins, and ensures all relays are set to the `LOW` (de-energized/disconnected) position to prevent start-up surges.

### 2. Monitoring (`Read Voltages` $\rightarrow$ `Classify`)
The controller reads AC waveforms from each phase sensor, calculates the RMS voltage, and applies hysteresis classification using previous state data.

### 3. Check Current Phase Health
The system prioritizes stability:
- If the current selected phase is **HEALTHY**, the system bypasses any switching logic, keeping the relay closed and writing normal status logs.
- If the current phase becomes **UNHEALTHY** (under-voltage, over-voltage, or phase loss), a state transition is triggered.

### 4. Safe Disconnection & Dead-time Delay
- All output relay pins are immediately written `LOW`.
- The system waits for `SWITCH_DELAY_MS` (2 seconds). During this time, the load is isolated, allowing electrical arcs in the contactors to collapse.

### 5. Search Healthy Phase
The controller searches the remaining phases:
- **Priority Mode**: Checks R, then Y, then B.
- **Best-Voltage Mode**: Checks which healthy phase is closest to 230V.
- If a healthy line is found, its relay is energized. If none are healthy, all relays remain open.

### 6. Logging and Repetition
The loop writes state variables, voltage readings, and event codes to the Serial output / CSV file, waits for the polling delay (500ms), and restarts the measurement cycle.
