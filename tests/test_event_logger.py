import pytest
import os
import csv
import sys

# Ensure src directory is available in search path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.event_logger as logger

def test_event_logger_writes_header_and_row(tmp_path):
    """Verifies that the CSV logger creates the file, writes the headers, and appends a row correctly."""
    # Use pytest tmp_path fixture to generate a clean local directory and file
    log_file = os.path.join(tmp_path, "test_phase_log.csv")
    
    # 1. Assert that the file does not exist initially
    assert not os.path.exists(log_file)
    
    # 2. Log an event
    logger.log_event(
        filepath=log_file,
        r_volt=229.5,
        y_volt=228.7,
        b_volt=231.1,
        r_status="HEALTHY",
        y_status="HEALTHY",
        b_status="HEALTHY",
        selected_phase="R",
        event="NORMAL",
        mode="priority"
    )
    
    # 3. Assert that the file has been created
    assert os.path.exists(log_file)
    
    # 4. Verify file content
    with open(log_file, mode='r', newline='') as f:
        reader = csv.reader(f)
        rows = list(reader)
        
    # Check headers
    assert len(rows) >= 2
    assert rows[0] == logger.HEADERS
    
    # Check row values
    data_row = rows[1]
    # Date (index 0) and Time (index 1) are generated dynamically inside log_event
    assert data_row[2] == "229.5" # R Volt
    assert data_row[3] == "228.7" # Y Volt
    assert data_row[4] == "231.1" # B Volt
    assert data_row[5] == "HEALTHY" # R Status
    assert data_row[6] == "HEALTHY" # Y Status
    assert data_row[7] == "HEALTHY" # B Status
    assert data_row[8] == "R"       # Selected Phase
    assert data_row[9] == "NORMAL"  # Event
    assert data_row[10] == "priority" # Mode
