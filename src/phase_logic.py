import time
from typing import Dict, Optional, Tuple
import src.config as config

# Status constants
STATUS_HEALTHY = "HEALTHY"
STATUS_UNDER_VOLTAGE = "UNDER_VOLTAGE"
STATUS_OVER_VOLTAGE = "OVER_VOLTAGE"
STATUS_PHASE_LOSS = "PHASE_LOSS"
STATUS_UNSTABLE = "UNSTABLE"
STATUS_SENSOR_ERROR = "SENSOR_ERROR"
STATUS_NO_HEALTHY = "NO_HEALTHY_PHASE"

def classify_phase(voltage: Optional[float]) -> str:
    """
    Classifies the health of a phase based on raw voltage without hysteresis.
    """
    if voltage is None or not isinstance(voltage, (int, float)) or voltage < 0:
        return STATUS_SENSOR_ERROR
    
    if voltage < config.PHASE_LOSS_LIMIT:
        return STATUS_PHASE_LOSS
    
    if voltage < config.UNDER_VOLTAGE_LIMIT:
        return STATUS_UNDER_VOLTAGE
    
    if voltage > config.OVER_VOLTAGE_LIMIT:
        return STATUS_OVER_VOLTAGE
    
    return STATUS_HEALTHY

def apply_hysteresis(previous_status: Optional[str], voltage: Optional[float]) -> str:
    """
    Applies voltage limits with hysteresis to determine phase status.
    Prevents rapid switching near threshold limits.
    """
    if voltage is None or not isinstance(voltage, (int, float)) or voltage < 0:
        return STATUS_SENSOR_ERROR
    
    if voltage < config.PHASE_LOSS_LIMIT:
        return STATUS_PHASE_LOSS
    
    # If no previous status exists, perform simple classification
    if previous_status is None:
        return classify_phase(voltage)
    
    # Hysteresis logic for recovery
    if previous_status in (STATUS_UNDER_VOLTAGE, STATUS_PHASE_LOSS):
        # Must rise above RECOVERY_LOW_LIMIT (190V) to be considered healthy again
        if voltage >= config.RECOVERY_LOW_LIMIT:
            if voltage > config.OVER_VOLTAGE_LIMIT:
                return STATUS_OVER_VOLTAGE
            return STATUS_HEALTHY
        return STATUS_UNDER_VOLTAGE
        
    elif previous_status == STATUS_OVER_VOLTAGE:
        # Must fall below RECOVERY_HIGH_LIMIT (245V) to be considered healthy again
        if voltage <= config.RECOVERY_HIGH_LIMIT:
            if voltage < config.UNDER_VOLTAGE_LIMIT:
                return STATUS_UNDER_VOLTAGE
            return STATUS_HEALTHY
        return STATUS_OVER_VOLTAGE
        
    else:
        # If previously healthy or other status, apply default limits
        return classify_phase(voltage)

def is_phase_healthy(voltage: Optional[float], previous_status: Optional[str] = None) -> bool:
    """
    Checks if a phase voltage is within healthy limits, taking hysteresis into account.
    """
    status = apply_hysteresis(previous_status, voltage)
    return status == STATUS_HEALTHY

def select_phase_priority(phase_voltages: Dict[str, float], current_phase: Optional[str], previous_statuses: Optional[Dict[str, str]] = None) -> Optional[str]:
    """
    Selects a phase based on strict priority logic (R -> Y -> B).
    If the current phase is healthy, it stays on it to avoid switching wear.
    """
    # 1. Stay on current phase if it is healthy
    if current_phase and current_phase in phase_voltages:
        prev_status = previous_statuses.get(current_phase) if previous_statuses else None
        if is_phase_healthy(phase_voltages[current_phase], prev_status):
            return current_phase
            
    # 2. Check other phases in priority order
    for phase in config.PHASE_PRIORITY:
        if phase in phase_voltages:
            prev_status = previous_statuses.get(phase) if previous_statuses else None
            if is_phase_healthy(phase_voltages[phase], prev_status):
                return phase
                
    # 3. No healthy phase found
    return None

def select_phase_best_voltage(phase_voltages: Dict[str, float], current_phase: Optional[str], previous_statuses: Optional[Dict[str, str]] = None) -> Optional[str]:
    """
    Selects the healthy phase whose voltage is closest to NOMINAL_VOLTAGE (230V).
    If the current phase is healthy, it stays on it to avoid switching chatter.
    """
    # 1. Stay on current phase if it is healthy
    if current_phase and current_phase in phase_voltages:
        prev_status = previous_statuses.get(current_phase) if previous_statuses else None
        if is_phase_healthy(phase_voltages[current_phase], prev_status):
            return current_phase
            
    # 2. Find all healthy phases and select the one closest to nominal voltage
    best_phase = None
    smallest_diff = float('inf')
    
    for phase, voltage in phase_voltages.items():
        prev_status = previous_statuses.get(phase) if previous_statuses else None
        if is_phase_healthy(voltage, prev_status):
            diff = abs(voltage - config.NOMINAL_VOLTAGE)
            if diff < smallest_diff:
                smallest_diff = diff
                best_phase = phase
                
    return best_phase

def select_phase(phase_voltages: Dict[str, float], current_phase: Optional[str], mode: str = "priority", previous_statuses: Optional[Dict[str, str]] = None) -> Optional[str]:
    """
    General entry point for selecting a phase based on the selected mode.
    """
    if mode == "best_voltage":
        return select_phase_best_voltage(phase_voltages, current_phase, previous_statuses)
    else:
        return select_phase_priority(phase_voltages, current_phase, previous_statuses)

def should_transfer(current_phase: Optional[str], phase_statuses: Dict[str, str]) -> bool:
    """
    Determines if the load needs to be transferred away from the current phase.
    True if current phase is not healthy, or if no phase is currently selected.
    """
    if current_phase is None:
        return True
    if current_phase not in phase_statuses:
        return True
    return phase_statuses[current_phase] != STATUS_HEALTHY

def safe_switch_phase(old_phase: Optional[str], new_phase: Optional[str]) -> Optional[str]:
    """
    Simulates physical relay interlocking and dead-time delay during phase switching.
    Ensures overlapping connection is physically impossible.
    """
    if old_phase == new_phase:
        return new_phase
        
    print("\n[SAFETY CONTROL] Initiating Safe Phase Switch...")
    if old_phase:
        print(f"[SAFETY CONTROL] Disconnecting Phase {old_phase} relay... (LOAD DISCONNECTED)")
    else:
        print("[SAFETY CONTROL] System starting up... (LOAD DISCONNECTED)")
        
    # Enforce interlocking: Ensure all relays are OFF
    print("[SAFETY CONTROL] Enforcing hardware interlocking: All phase relays set to OFF.")
    
    # Dead-time delay to prevent relay arcs and cross-phase short circuits
    delay = config.SWITCH_DELAY_SECONDS
    print(f"[SAFETY CONTROL] Commencing safe transfer delay (dead-time): {delay}s...")
    time.sleep(delay)
    
    if new_phase:
        print(f"[SAFETY CONTROL] Energizing Phase {new_phase} relay. Load is now online.")
    else:
        print("[SAFETY CONTROL] No healthy phase available. Load remains offline.")
        
    print("[SAFETY CONTROL] Phase switch completed successfully.\n")
    return new_phase
