import os
import csv
from datetime import datetime
from typing import Dict, Optional

# Columns: Date, Time, R Voltage, Y Voltage, B Voltage, R Status, Y Status, B Status, Selected Phase, Event, Mode
HEADERS = [
    "Date", "Time", "R Voltage", "Y Voltage", "B Voltage",
    "R Status", "Y Status", "B Status", "Selected Phase", "Event", "Mode"
]

def initialize_logger(filepath: str):
    """
    Ensures that the log directory exists and the log file has the correct headers.
    """
    directory = os.path.dirname(filepath)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)
        
    # If file does not exist, create it and write headers
    if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
        with open(filepath, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(HEADERS)

def log_event(
    filepath: str,
    r_volt: float,
    y_volt: float,
    b_volt: float,
    r_status: str,
    y_status: str,
    b_status: str,
    selected_phase: Optional[str],
    event: str,
    mode: str
):
    """
    Appends a new event log row to the CSV file.
    """
    initialize_logger(filepath)
    
    # Get current timestamp
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    
    selected_str = selected_phase if selected_phase else "NONE"
    
    row = [
        date_str,
        time_str,
        f"{r_volt:.1f}",
        f"{y_volt:.1f}",
        f"{b_volt:.1f}",
        r_status,
        y_status,
        b_status,
        selected_str,
        event,
        mode
    ]
    
    with open(filepath, mode='a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(row)
