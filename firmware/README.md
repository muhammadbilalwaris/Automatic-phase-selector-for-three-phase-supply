# PhasePilot: ESP32 Firmware Instructions

This folder contains the ESP32 control firmware for the **PhasePilot** automatic phase selector system.

## Folder Contents

- [esp32_phasepilot.ino](file:///c:/Automatic%20phase%20selector%20for%20three-phase%20supply/firmware/esp32_phasepilot/esp32_phasepilot.ino) - ESP32 Arduino sketch.

## Pinout Mapping

| Function | Pin Name | GPIO Pin | Type | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Phase R Input** | `PIN_SENSOR_R` | GPIO 34 | Analog In (ADC1_CH6) | ZMPT101B analog output |
| **Phase Y Input** | `PIN_SENSOR_Y` | GPIO 35 | Analog In (ADC1_CH7) | ZMPT101B analog output |
| **Phase B Input** | `PIN_SENSOR_B` | GPIO 32 | Analog In (ADC1_CH4) | ZMPT101B analog output |
| **Relay R Out** | `PIN_RELAY_R` | GPIO 25 | Digital Out | High = Phase R active |
| **Relay Y Out** | `PIN_RELAY_Y` | GPIO 26 | Digital Out | High = Phase Y active |
| **Relay B Out** | `PIN_RELAY_B` | GPIO 27 | Digital Out | High = Phase B active |
| **Buzzer Out** | `PIN_BUZZER` | GPIO 14 | Digital Out | Alarm buzzer |
| **Auto/Manual Sw** | `PIN_MODE_SW` | GPIO 13 | Digital In (Pull-up) | Low = Auto, High = Manual |

## System Parameters

- **Nominal Voltage**: 230 V AC
- **Under-Voltage Limit**: 180 V AC (recovers at 190 V AC)
- **Over-Voltage Limit**: 250 V AC (recovers at 245 V AC)
- **Phase Loss Threshold**: 50 V AC (voltages below this indicate a missing phase)
- **Dead-time Delay**: 2000 ms (enforced in software to prevent overlapping phase activation)

## Compilation & Upload Instructions

1. **Prerequisites**:
   - Install [Arduino IDE](https://www.arduino.cc/en/software).
   - Install the ESP32 board library. Open Arduino IDE, go to **File -> Preferences -> Additional Boards Manager URLs**, and add:
     ```text
     https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
     ```
   - Go to **Tools -> Board -> Boards Manager**, search for `esp32` by Expressif, and install.

2. **Open the Sketch**:
   - Open [esp32_phasepilot.ino](file:///c:/Automatic%20phase%20selector%20for%20three-phase%20supply/firmware/esp32_phasepilot/esp32_phasepilot.ino) in Arduino IDE.

3. **Configure Settings**:
   - Select your board under **Tools -> Board -> ESP32 Arduino** (e.g., `ESP32 Dev Module`).
   - Select the correct COM port under **Tools -> Port**.

4. **Compile and Upload**:
   - Click the **Verify** button (check mark) to compile and check for errors.
   - Click the **Upload** button (arrow) to flash the code to the ESP32.

## Safe Testing Instructions (Low Voltage)

> [!WARNING]
> Do NOT connect the ESP32 pins to 230V AC directly. That will destroy your board and is extremely dangerous.

To safely test the firmware on your workbench:
1. Connect three **10kΩ Potentiometers** to the analog inputs (GPIO 34, 35, 32) using a 3.3V DC supply from the ESP32.
2. Turning the potentiometers simulates fluctuating phase voltages (0V to 3.3V translates to simulated AC voltages via mapping).
3. Connect **LEDs** (red, yellow, blue) to the relay output pins (GPIO 25, 26, 27) with 330Ω resistors to represent the active relays.
4. Verify that only one LED is turned ON at any time, and when you change inputs to cause a phase switch, all LEDs go OFF for exactly 2 seconds (dead-time) before the next one turns ON.
