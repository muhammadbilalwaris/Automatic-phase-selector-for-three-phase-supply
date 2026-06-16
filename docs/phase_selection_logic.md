# PhasePilot: Phase Selection Logic and Hysteresis

This document explains the mathematical rules and algorithm flows used in **PhasePilot** to classify phase voltages and select the healthiest line safely.

---

## 1. Phase Classification Boundaries

Phase voltages ($V_{phase}$) are continuously monitored and categorized into one of five states:

1. **PHASE_LOSS**: The phase is missing or disconnected.
2. **UNDER_VOLTAGE**: The phase voltage is too low to power standard single-phase appliances safely.
3. **OVER_VOLTAGE**: The phase voltage is too high, risking equipment damage.
4. **HEALTHY**: The phase voltage is within safe operational limits.
5. **SENSOR_ERROR**: The voltage reading is negative or invalid.

```
       0V        50V            180V                       250V
────────┼─────────┼──────────────┼──────────────────────────┼─────────► Voltage
  SENSOR│  PHASE  │    UNDER     │         HEALTHY          │  OVER
  ERROR │  LOSS   │   VOLTAGE    │                          │ VOLTAGE
```

### Absolute Voltage Thresholds
- **Nominal Voltage ($V_{nom}$)**: $230.0\text{ V AC}$
- **Over-Voltage Limit ($V_{over}$)**: $250.0\text{ V AC}$
- **Under-Voltage Limit ($V_{under}$)**: $180.0\text{ V AC}$
- **Phase Loss Limit ($V_{loss}$)**: $50.0\text{ V AC}$

---

## 2. Hysteresis Protection

Voltage levels can fluctuate rapidly near the boundaries ($180\text{V}$ and $250\text{V}$) due to load variations. Hysteresis prevents the relays from rapidly switching back and forth (chattering), which could wear out contactors and disrupt connected appliances.

### Hysteresis Recovery Bounds
- **Lower Recovery Limit ($V_{rec\_low}$)**: $190.0\text{ V AC}$
- **Upper Recovery Limit ($V_{rec\_high}$)**: $245\text{ V AC}$

### State Transition Rules
- If a phase drops below $180\text{V}$, it is classified as **UNDER_VOLTAGE**. It remains in this state until its voltage climbs back above **$190\text{V}$**.
- If a phase rises above $250\text{V}$, it is classified as **OVER_VOLTAGE**. It remains in this state until its voltage falls below **$245\text{V}$**.

```
              ┌──────────────────────────────────────────────┐
              │                                              │
              │                 HEALTHY                      │
              │                                              │
              └───────┬──────────────────────────────▲───────┘
                      │                              │
             drops below $180\text{V}$              rises above $190\text{V}$
                      │                              │
              ┌───────▼──────────────────────────────┴───────┐
              │                                              │
              │               UNDER_VOLTAGE                  │
              │                                              │
              └──────────────────────────────────────────────┘
```

---

## 3. Phase Selection Modes

Once the state of each phase is classified, the controller runs one of two selection algorithms:

### Mode A: Priority Mode (Default)
In Priority Mode, the controller strictly prefers phases in the order: **Phase R $\rightarrow$ Phase Y $\rightarrow$ Phase B**.

1. **Rule of Stability**: If the currently selected phase is `HEALTHY`, stay on it, even if a higher-priority phase becomes healthy. This minimizes relay switching wear.
2. **Transfer Rule**: If the current phase becomes unhealthy, the system selects the highest-priority phase that is currently `HEALTHY`.
3. **Shutdown Rule**: If no phases are healthy, the load is disconnected.

### Mode B: Best-Voltage Mode
In Best-Voltage Mode, the controller selects the phase whose voltage is closest to the nominal $230\text{V}$.

1. **Rule of Stability**: To avoid chatter between phases with similar voltages (e.g. Phase R at $229\text{V}$ and Phase Y at $231\text{V}$), the system stays on the current phase as long as it remains `HEALTHY`.
2. **Transfer Rule**: If the current phase fails, the system scans all `HEALTHY` phases and selects the one with the minimum deviation:
   $$\text{Deviation} = |V_{phase} - 230.0\text{ V}|$$
3. **Shutdown Rule**: If no phases are healthy, the load is disconnected.

---

## 4. Safe Switch Dead-Time Logic

When a phase transition occurs (e.g. from R to Y), the switching sequence must enforce a dead-time delay:

```
Selected Phase: R             ALL RELAYS OFF (Dead-time)        Selected Phase: Y
 ──────────────┐                                                 ┌──────────────
               │                                                 │
               └─────────────────────────────────────────────────┘
               ◄────────────── 2.0 Seconds (Delay) ──────────────►
```

1. **Disconnect Command**: Send `LOW` signals to all three phase relay control pins.
2. **Interlock Verification**: Confirm all pins are set `LOW`.
3. **Arc Suppression Delay**: Wait for $2.0\text{ seconds}$ (`SWITCH_DELAY_SECONDS`). This delay allows any electrical arcing across the opening contacts of the previous relay to extinguish before the contacts of the new relay close.
4. **Connect Command**: Send a `HIGH` signal to the selected relay control pin.
