import json
import os
from datetime import datetime

HISTORY_FILE = "scan_history.json"

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []

def save_scan(scan_data):
    """
    Saves a scan entry to history.
    scan_data should contain: url, timestamp, status, forms_found, ui_issues, pdf_report, excel_report
    """
    history = load_history()
    
    entry = {
        "id": int(datetime.now().timestamp()), # Simple ID
        "url": scan_data.get("url"),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": scan_data.get("status", "Unknown"),
        "forms_found": scan_data.get("forms_found", 0),
        "ui_issues": scan_data.get("ui_issues", 0),
        "pdf_report": scan_data.get("pdf_report"),
        "excel_report": scan_data.get("excel_report")
    }
    
    # Prepend to list (newest first)
    history.insert(0, entry)
    
    # Keep only last 50 scans
    if len(history) > 50:
        history = history[:50]
        
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)
    
    return entry

def get_history():
    return load_history()
