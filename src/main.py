import os
import sys
import time
from typing import Dict

# Add workspace directory to path if running directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.config as config
import src.phase_logic as logic
import src.simulator as simulator
import src.event_logger as logger

def print_header():
    print("=" * 60)
    print("       PHASEPILOT: AUTOMATIC PHASE SELECTOR SIMULATOR       ")
    print("   Safe Phase Selection Logic and Grid Fault Simulation   ")
    print("=" * 60)

def select_scenario() -> str:
    scenarios = [
        ("1", "All Phases Normal (Healthy and Stable grid)", "all_normal"),
        ("2", "Phase R Failure (Complete loss of Phase R)", "r_phase_fail"),
        ("3", "Phase Y Under-Voltage (Y drops to 165V)", "y_phase_under_voltage"),
        ("4", "Phase B Over-Voltage (B swells to 260V)", "b_phase_over_voltage"),
        ("5", "All Phases Unhealthy (System shuts down)", "all_unhealthy"),
        ("6", "Unstable Grid Supply (Hysteresis and timing test)", "unstable_supply"),
        ("7", "Random Grid Faults (Sags, swells, and random outages)", "random_faults")
    ]
    
    print("\n--- Select Grid Simulation Scenario ---")
    for num, desc, _ in scenarios:
        print(f" [{num}] {desc}")
        
    while True:
        choice = input("Enter choice (1-7) [Default: 1]: ").strip()
        if not choice:
            return "all_normal"
        for num, _, name in scenarios:
            if choice == num:
                return name
        print("Invalid choice. Please choose 1-7.")

def select_mode() -> str:
    print("\n--- Select Phase Selection Algorithm ---")
    print(" [1] Priority Mode (Prefers R -> Y -> B)")
    print(" [2] Best-Voltage Mode (Prefers phase closest to 230V)")
    
    while True:
        choice = input("Enter choice (1-2) [Default: 1]: ").strip()
        if not choice:
            return "priority"
        if choice == "1":
            return "priority"
        if choice == "2":
            return "best_voltage"
        print("Invalid choice. Please choose 1 or 2.")

def run_simulation():
    print_header()
    scenario = select_scenario()
    mode = select_mode()
    
    print("\n" + "="*50)
    print(f"Starting simulation. Mode: {mode.upper()} | Scenario: {scenario.upper()}")
    print("Press Ctrl+C to stop and exit the simulation.")
    print("="*50 + "\n")
    
    # Initialize logger
    logger.initialize_logger(config.LOG_FILE)
    
    # State tracking
    current_phase = None
    previous_statuses = {p: logic.STATUS_HEALTHY for p in config.PHASE_PRIORITY}
    step = 0
    
    try:
        while True:
            # 1. Fetch simulated voltages for this step
            voltages = simulator.get_voltages(scenario, step)
            
            # 2. Classify status for each phase, applying hysteresis
            statuses = {}
            for phase in config.PHASE_PRIORITY:
                v = voltages[phase]
                prev_s = previous_statuses.get(phase)
                statuses[phase] = logic.apply_hysteresis(prev_s, v)
                
            # Update previous statuses for the next tick
            previous_statuses = statuses.copy()
            
            # 3. Determine best phase selection
            target_phase = logic.select_phase(voltages, current_phase, mode, statuses)
            
            # 4. Check if switching is required
            event = "NORMAL"
            if target_phase != current_phase:
                # Enforce safe switching logic (dead-time & interlocking)
                old_phase = current_phase
                current_phase = logic.safe_switch_phase(old_phase, target_phase)
                
                # Determine transition event
                if current_phase == "R":
                    event = "SWITCHED_TO_R"
                elif current_phase == "Y":
                    event = "SWITCHED_TO_Y"
                elif current_phase == "B":
                    event = "SWITCHED_TO_B"
                else:
                    event = "LOAD_DISCONNECTED"
            else:
                # Selected phase is stable, check for secondary faults on unused lines
                any_fault = any(s != logic.STATUS_HEALTHY for s in statuses.values())
                if current_phase is None:
                    event = "NO_HEALTHY_PHASE"
                elif any_fault:
                    event = "PHASE_FAULT_DETECTED"
                else:
                    event = "NORMAL"
            
            # 5. Print live dashboard to console
            print(f"--- Time Step: {step} ---")
            for phase in config.PHASE_PRIORITY:
                v = voltages[phase]
                s = statuses[phase]
                color_bullet = "●"
                if s == logic.STATUS_HEALTHY:
                    print(f" {phase}: {v:5.1f} V | \033[92m{s:15s}\033[0m") # Green
                elif s == logic.STATUS_PHASE_LOSS:
                    print(f" {phase}: {v:5.1f} V | \033[91m{s:15s}\033[0m") # Red
                elif s in (logic.STATUS_UNDER_VOLTAGE, logic.STATUS_OVER_VOLTAGE):
                    print(f" {phase}: {v:5.1f} V | \033[93m{s:15s}\033[0m") # Yellow
                else:
                    print(f" {phase}: {v:5.1f} V | \033[95m{s:15s}\033[0m") # Magenta
                    
            print(f" Selected Phase : {current_phase if current_phase else '\033[91mOFF (Load Disconnected)\033[0m'}")
            print(f" Mode           : {mode}")
            print(f" Event Status   : {event}")
            print(f" Log File       : {config.LOG_FILE}")
            print("-" * 30 + "\n")
            
            # 6. Log event to CSV file
            logger.log_event(
                config.LOG_FILE,
                voltages["R"], voltages["Y"], voltages["B"],
                statuses["R"], statuses["Y"], statuses["B"],
                current_phase,
                event,
                mode
            )
            
            # Increment simulation step and pause
            step += 1
            time.sleep(1.5)
            
    except KeyboardInterrupt:
        print("\nSimulation stopped by user.")
        print(f"Logs successfully written to: {config.LOG_FILE}")
        print("Goodbye!")
        sys.exit(0)

if __name__ == "__main__":
    run_simulation()
