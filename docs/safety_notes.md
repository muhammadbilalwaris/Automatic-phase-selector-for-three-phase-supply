# PhasePilot: Safety Guidelines and Precautions

> [!CAUTION]
> **HIGH VOLTAGE WARNING**
> - Working with 230V/400V AC utility power carries a significant risk of electrical shock, severe burns, and electrocution.
> - Improper connection can result in explosions, fires, and equipment damage.
> - Only qualified and licensed electricians or electrical engineers should perform work involving utility AC mains wiring.

---

## 1. Core Safety Rules

1. **Never Work on Live Circuits**: Always disconnect the master Circuit Breaker (MCB) and verify with a reliable multimeter that the circuit is dead before touching any wiring.
2. **Double Isolation**: Ensure that the low-voltage microcontroller (ESP32) is completely isolated from the high-voltage AC mains. Always use step-down transformers or opto-isolated voltage sensor boards (e.g., ZMPT101B). Do not use direct resistive divider networks.
3. **Hardware Interlocking**: Never rely purely on software to prevent cross-phase connections. Use relays or contactors that are mechanically or electrically interlocked (auxiliary contacts wiring) to ensure it is physically impossible to energize two phase switches simultaneously.
4. **Enclosures**: All AC mains terminal blocks, contactors, and relays must be housed in a dust-proof, fire-resistant, grounded metal or high-impact plastic electrical enclosure (IP65+ recommended).

---

## 2. Low-Voltage Bench Testing

To test this project safely, we recommend implementing the **Low-Voltage Simulation Method** instead of testing with live mains voltage:

```
          [ +3.3V DC Source ]
                  │
         ┌────────┼────────┐
         ▼        ▼        ▼
       [Pot1]   [Pot2]   [Pot3]  <-- Simulates Phase Voltages
         │        │        │
         ▼        ▼        ▼
       GPIO34   GPIO35   GPIO32  <-- ESP32 Analog Inputs
```

1. **Use Potentiometers**: Wire three 10kΩ potentiometers to the ESP32 analog pins. Sweep the dials between 0V and 3.3V to simulate phase line voltages from 0V to 300V AC.
2. **Use LED Indicators**: Connect low-power LEDs to the relay outputs (GPIO 25, 26, 27). Verify that the switching delays and logic work correctly under all simulated faults without ever handling AC mains.
3. **Signal Generators**: Alternatively, use a function generator supplying a low-voltage safe AC signal (e.g., 0-5V peak-to-peak, 50Hz) to test the ADC peak-to-peak detection code safely.

---

## 3. Circuit Protection Features

If a physical prototype is built, the following protective components must be integrated:

- **Miniature Circuit Breakers (MCB)**: Use a 3-pole MCB at the input side (R, Y, B phases) and a 1-pole MCB at the load output. Match the current ratings to the load and wire gauges.
- **Fuses**: Place fast-acting glass fuses (e.g., 500mA) on the input sensing lines of the ZMPT101B modules to protect the sensing circuitry from surge currents.
- **RC Snubbers**: Connect RC snubber networks (100Ω + 0.1µF) across the relay contacts to suppress electrical noise and arcing when switching inductive loads.
- **Earthing**: Ensure the main earth ground line is securely bonded to the load socket and any metal chassis parts.
