import pytest
import sys
import os

# Ensure src directory is available in search path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.phase_logic as logic
import src.config as config

def test_all_phases_healthy_selects_r():
    """All phases healthy, priority mode selects R."""
    voltages = {"R": 230.0, "Y": 228.0, "B": 231.0}
    selected = logic.select_phase(voltages, current_phase=None, mode="priority")
    assert selected == "R"

def test_r_failed_selects_y():
    """R failed, Y and B healthy, priority mode selects Y."""
    voltages = {"R": 0.0, "Y": 228.0, "B": 231.0}
    # Initial status mapping for simulation/hysteresis
    statuses = {"R": logic.STATUS_PHASE_LOSS, "Y": logic.STATUS_HEALTHY, "B": logic.STATUS_HEALTHY}
    selected = logic.select_phase(voltages, current_phase=None, mode="priority", previous_statuses=statuses)
    assert selected == "Y"

def test_r_and_y_failed_selects_b():
    """R and Y failed, B healthy, priority mode selects B."""
    voltages = {"R": 170.0, "Y": 0.0, "B": 232.0}
    statuses = {"R": logic.STATUS_UNDER_VOLTAGE, "Y": logic.STATUS_PHASE_LOSS, "B": logic.STATUS_HEALTHY}
    selected = logic.select_phase(voltages, current_phase=None, mode="priority", previous_statuses=statuses)
    assert selected == "B"

def test_all_phases_failed_selects_none():
    """All phases failed, selects None."""
    voltages = {"R": 0.0, "Y": 160.0, "B": 260.0}
    selected = logic.select_phase(voltages, current_phase=None, mode="priority")
    assert selected is None

def test_over_voltage_phase_rejected():
    """Over-voltage phase is rejected."""
    voltages = {"R": 260.0, "Y": 170.0, "B": 0.0}
    statuses = {"R": logic.STATUS_OVER_VOLTAGE, "Y": logic.STATUS_UNDER_VOLTAGE, "B": logic.STATUS_PHASE_LOSS}
    selected = logic.select_phase(voltages, current_phase=None, mode="priority", previous_statuses=statuses)
    assert selected is None

def test_under_voltage_phase_rejected():
    """Under-voltage phase is rejected."""
    voltages = {"R": 175.0, "Y": 170.0, "B": 228.0}
    selected = logic.select_phase(voltages, current_phase=None, mode="priority")
    assert selected == "B"

def test_best_voltage_mode_selection():
    """Best-voltage mode selects phase closest to 230 V."""
    # R is 225V (diff = 5V), Y is 231V (diff = 1V), B is 234V (diff = 4V)
    voltages = {"R": 225.0, "Y": 231.0, "B": 234.0}
    selected = logic.select_phase(voltages, current_phase=None, mode="best_voltage")
    assert selected == "Y"

def test_current_healthy_phase_remains_selected():
    """Current healthy phase remains selected to avoid switching chatter."""
    # In priority mode, Y is active and healthy. R is also healthy.
    # The system should stay on Y because it's healthy, avoiding switching wear.
    voltages = {"R": 230.0, "Y": 228.0, "B": 231.0}
    selected = logic.select_phase(voltages, current_phase="Y", mode="priority")
    assert selected == "Y"

def test_no_double_phase_activation():
    """Ensure selection logic strictly returns at most one phase identifier."""
    # Under multiple fault / configuration settings, check that we only get a single string or None
    voltages = {"R": 232.0, "Y": 228.0, "B": 231.0}
    
    # Priority
    selected_p = logic.select_phase(voltages, current_phase=None, mode="priority")
    assert isinstance(selected_p, (str, type(None)))
    assert selected_p in ("R", "Y", "B", None)
    
    # Best voltage
    selected_bv = logic.select_phase(voltages, current_phase=None, mode="best_voltage")
    assert isinstance(selected_bv, (str, type(None)))
    assert selected_bv in ("R", "Y", "B", None)

def test_hysteresis_logic():
    """Verifies that hysteresis rules prevent immediate recovery near limits."""
    # 1. Under-voltage recovery
    # Drop below 180V -> UNDER_VOLTAGE
    status1 = logic.apply_hysteresis(previous_status=None, voltage=175.0)
    assert status1 == logic.STATUS_UNDER_VOLTAGE
    
    # Rises to 185V -> Should still be UNDER_VOLTAGE (has not crossed recovery limit 190V)
    status2 = logic.apply_hysteresis(previous_status=logic.STATUS_UNDER_VOLTAGE, voltage=185.0)
    assert status2 == logic.STATUS_UNDER_VOLTAGE
    
    # Rises to 191V -> Should become HEALTHY
    status3 = logic.apply_hysteresis(previous_status=logic.STATUS_UNDER_VOLTAGE, voltage=191.0)
    assert status3 == logic.STATUS_HEALTHY

    # 2. Over-voltage recovery
    # Rises above 250V -> OVER_VOLTAGE
    status4 = logic.apply_hysteresis(previous_status=None, voltage=255.0)
    assert status4 == logic.STATUS_OVER_VOLTAGE
    
    # Falls to 247V -> Should still be OVER_VOLTAGE (has not dropped below recovery limit 245V)
    status5 = logic.apply_hysteresis(previous_status=logic.STATUS_OVER_VOLTAGE, voltage=247.0)
    assert status5 == logic.STATUS_OVER_VOLTAGE
    
    # Falls to 242V -> Should become HEALTHY
    status6 = logic.apply_hysteresis(previous_status=logic.STATUS_OVER_VOLTAGE, voltage=242.0)
    assert status6 == logic.STATUS_HEALTHY
