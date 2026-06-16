# Configuration settings for PhasePilot

# Voltage Parameters (in Volts AC)
NOMINAL_VOLTAGE = 230.0
UNDER_VOLTAGE_LIMIT = 180.0
OVER_VOLTAGE_LIMIT = 250.0

# Recovery Voltage Thresholds (Hysteresis)
# A phase must recover within these safe bounds to be considered healthy again
RECOVERY_LOW_LIMIT = 190.0   # Must rise above 190V to recover from under-voltage
RECOVERY_HIGH_LIMIT = 245.0  # Must fall below 245V to recover from over-voltage

# Below this voltage, a phase is considered completely lost/missing
PHASE_LOSS_LIMIT = 50.0

# System Timers (in seconds)
SWITCH_DELAY_SECONDS = 2      # Safe transfer dead-time between phase relays
STABILITY_TIME_SECONDS = 3    # Required duration of stable voltage before marking healthy

# Phase Selection Algorithm Selection
# Options: "priority" (strict R -> Y -> B) or "best_voltage" (closest to NOMINAL_VOLTAGE)
SELECTION_MODE = "priority"
PHASE_PRIORITY = ["R", "Y", "B"]

# Event Logger Settings
LOG_FILE = "data/sample_phase_log.csv"
