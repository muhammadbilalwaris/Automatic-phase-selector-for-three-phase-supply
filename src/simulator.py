import random
import math
from typing import Dict

# Preset scenarios that return phase voltages {"R": voltage, "Y": voltage, "B": voltage}
def get_all_normal(step: int) -> Dict[str, float]:
    """All phases healthy and stable near nominal 230V."""
    # Add minor noise (+/- 1.5V)
    noise_r = math.sin(step * 0.5) * 1.5
    noise_y = math.cos(step * 0.5) * 1.2
    noise_b = math.sin(step * 0.3) * 1.8
    return {
        "R": round(230.0 + noise_r, 1),
        "Y": round(227.0 + noise_y, 1),
        "B": round(232.0 + noise_b, 1)
    }

def get_r_phase_fail(step: int) -> Dict[str, float]:
    """Phase R drops to zero (Phase Loss), Y and B are healthy."""
    noise_y = math.sin(step * 0.4) * 1.0
    noise_b = math.cos(step * 0.4) * 1.5
    return {
        "R": 0.0,
        "Y": round(228.0 + noise_y, 1),
        "B": round(231.0 + noise_b, 1)
    }

def get_y_phase_under_voltage(step: int) -> Dict[str, float]:
    """Phase Y experiences under-voltage (e.g. 165V), R and B are healthy."""
    noise_r = math.sin(step * 0.3) * 1.0
    noise_y = math.sin(step * 0.6) * 2.0
    noise_b = math.cos(step * 0.3) * 1.2
    return {
        "R": round(229.5 + noise_r, 1),
        "Y": round(165.0 + noise_y, 1), # Well below 180V
        "B": round(230.5 + noise_b, 1)
    }

def get_b_phase_over_voltage(step: int) -> Dict[str, float]:
    """Phase B experiences over-voltage (e.g. 260V), R and Y are healthy."""
    noise_r = math.cos(step * 0.5) * 1.1
    noise_y = math.sin(step * 0.5) * 1.4
    noise_b = math.sin(step * 0.2) * 2.5
    return {
        "R": round(231.0 + noise_r, 1),
        "Y": round(226.5 + noise_y, 1),
        "B": round(260.0 + noise_b, 1) # Well above 250V
    }

def get_all_unhealthy(step: int) -> Dict[str, float]:
    """All phases are out of safe bounds (no healthy phase)."""
    # R under-voltage, Y over-voltage, B phase loss
    return {
        "R": 170.0 + (step % 5),        # 170V - 174V (under-voltage)
        "Y": 258.0 - (step % 5),        # 258V - 254V (over-voltage)
        "B": 0.0                        # 0V (phase loss)
    }

def get_unstable_supply(step: int) -> Dict[str, float]:
    """
    Simulates highly unstable voltages that fluctuate above and below limits.
    Useful for testing hysteresis and stability delays.
    """
    # Phase R hovers around under-voltage limit (180V)
    # Phase Y hovers around over-voltage limit (250V)
    # Phase B alternates between complete loss and normal voltage
    r_val = 180.0 + 15.0 * math.sin(step * 0.8) # Swings 165V - 195V
    y_val = 247.0 + 8.0 * math.cos(step * 0.8)  # Swings 239V - 255V
    
    # B alternates every 10 steps
    b_val = 228.0 + random.uniform(-2, 2) if (step // 10) % 2 == 0 else 10.0
    
    return {
        "R": round(r_val, 1),
        "Y": round(y_val, 1),
        "B": round(b_val, 1)
    }

def get_random_faults(step: int) -> Dict[str, float]:
    """Simulates random grid anomalies, sag, swell, and dropouts."""
    # Base voltages
    r = 230.0
    y = 230.0
    b = 230.0
    
    # Introduce random severe anomalies
    rand = random.random()
    if rand < 0.15:
        # Phase loss
        r = 0.0
    elif rand < 0.3:
        # Under-voltage sag
        y = random.uniform(150.0, 175.0)
    elif rand < 0.45:
        # Over-voltage swell
        b = random.uniform(255.0, 270.0)
    else:
        # Normal fluctuation
        r += random.uniform(-10, 10)
        y += random.uniform(-10, 10)
        b += random.uniform(-10, 10)
        
    return {
        "R": round(max(0.0, r), 1),
        "Y": round(max(0.0, y), 1),
        "B": round(max(0.0, b), 1)
    }

def get_voltages(scenario: str, step: int) -> Dict[str, float]:
    """
    Main dispatch function to get simulated phase voltages based on scenario.
    """
    scenarios = {
        "all_normal": get_all_normal,
        "r_phase_fail": get_r_phase_fail,
        "y_phase_under_voltage": get_y_phase_under_voltage,
        "b_phase_over_voltage": get_b_phase_over_voltage,
        "all_unhealthy": get_all_unhealthy,
        "unstable_supply": get_unstable_supply,
        "random_faults": get_random_faults
    }
    
    func = scenarios.get(scenario, get_all_normal)
    return func(step)
