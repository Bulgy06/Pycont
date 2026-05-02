#!/usr/bin/env python3
"""
AI Sentinel v3.0 - Adaptive Threat Response System
Features:
1. Real-time Monitoring
2. Smart Decision Logic (Freeze vs. Kill)
3. Black Box Forensic Logging
"""

import time
import os
import sys
import collections
import statistics
import json
from datetime import datetime

# --- Configuration ---
CGROUP_DIR = "/sys/fs/cgroup/adocker"
MEMORY_FILE = f"{CGROUP_DIR}/memory.current"
FREEZE_FILE = f"{CGROUP_DIR}/cgroup.freeze"
PROCS_FILE = f"{CGROUP_DIR}/cgroup.procs"
LOG_FILE = "incident_report.json"

HISTORY_LEN = 20    # Learning window
Z_THRESHOLD = 3.0   # Sensitivity for anomalies
KILL_THRESHOLD_MB = 40.0 # Emergency Kill Limit (Hard limit is 50MB)

def get_memory_usage():
    try:
        with open(MEMORY_FILE, 'r') as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0

def log_incident(usage_mb, z_score, action, reason):
    """Black Box Forensic Logging"""
    incident = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "event": "THREAT_DETECTED",
        "reason": reason,
        "memory_usage_mb": round(usage_mb, 2),
        "z_score": round(z_score, 2),
        "action_taken": action
    }
    
    try:
        data = []
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, 'r') as f:
                try: data = json.load(f)
                except: data = []
        
        data.append(incident)
        with open(LOG_FILE, 'w') as f:
            json.dump(data, f, indent=4)
            
        print(f"\n[BLACK BOX] Forensic record saved to {LOG_FILE}")
    except Exception as e:
        print(f"[ERROR] Logging failed: {e}")

def freeze_container(usage_mb, z_score):
    """Action: FREEZE (Cryo-Stasis)"""
    print(f"\n\n[AI SENTINEL]  SUSPICIOUS ACTIVITY! (Usage: {usage_mb:.1f}MB)")
    print("[AI SENTINEL]  Freezing container for forensic analysis...")
    
    log_incident(usage_mb, z_score, "CRYO_STASIS", "Suspicious Spike (Investigation)")
    
    try:
        with open(FREEZE_FILE, 'w') as f:
            f.write("1")
        print("[AI SENTINEL] ✅ Container Frozen. Admin inspection required.")
    except Exception as e:
        print(f"[ERROR] Freeze failed: {e}")
    sys.exit(0)

def kill_container(usage_mb, z_score):
    """Action: KILL (Emergency Neutralization)"""
    print(f"\n\n[AI SENTINEL] 🔴 CRITICAL EMERGENCY! (Usage: {usage_mb:.1f}MB)")
    print("[AI SENTINEL]  Imminent Breach Detected. TERMINATING...")
    
    log_incident(usage_mb, z_score, "TERMINATED", "Critical Memory Overflow")
    
    try:
        with open(PROCS_FILE, 'r') as f:
            for pid in f.read().split():
                os.kill(int(pid), 9) # SIGKILL
        print("[AI SENTINEL] ✅ Threat Eliminated.")
    except Exception as e:
        print(f"[ERROR] Kill failed: {e}")
    sys.exit(0)

def visual_bar(usage_mb, limit_mb=50, status="NORMAL"):
    percent = min(1.0, usage_mb / limit_mb)
    bar_len = 30
    filled = int(bar_len * percent)
    bar = "█" * filled + "░" * (bar_len - filled)
    
    color = "\033[92m" # Green
    if percent > 0.5: color = "\033[93m" # Yellow
    if percent > 0.8: color = "\033[91m" # Red
    if status != "NORMAL": color = "\033[5;91m" # Blinking Red
    
    # Corrected ANSI Reset Code here:
    return f"{color}[{bar}] {usage_mb:.2f} MB\033[0m"

def main():
    print("🔵 [AI SENTINEL] Initializing Adaptive Defense Model...")
    history = collections.deque([100000] * HISTORY_LEN, maxlen=HISTORY_LEN)

    print("🟢 [AI SENTINEL] Active. Monitoring for Anomalies...")
    
    try:
        while True:
            current_bytes = get_memory_usage()
            current_mb = current_bytes / (1024 * 1024)
            
            # Statistics
            mean = statistics.mean(history)
            stdev = statistics.stdev(history) if len(history) > 1 else 1
            if stdev == 0: stdev = 1
            z_score = (current_bytes - mean) / stdev
            
            status = "NORMAL"
            
            # --- DECISION LOGIC ---
            
            # Condition 1: CRITICAL THREAT (Usage > 40MB) -> KILL
            if current_mb > KILL_THRESHOLD_MB:
                status = "CRITICAL"
                kill_container(current_mb, z_score)
                
            # Condition 2: SUSPICIOUS ANOMALY (High Z-Score + Usage > 15MB) -> FREEZE
            elif z_score > Z_THRESHOLD and current_mb > 15.0:
                status = "ANOMALY"
                freeze_container(current_mb, z_score)
            
            # Update Dashboard
            sys.stdout.write(f"\r{visual_bar(current_mb, 50, status)} | Baseline: {mean/1024/1024:.1f}MB")
            sys.stdout.flush()
            
            history.append(current_bytes)
            time.sleep(0.2)
            
    except KeyboardInterrupt:
        print("\n[AI SENTINEL] Stopped.")

if __name__ == "__main__":
    if os.geteuid() != 0:
        print("Run as root (sudo)")
        sys.exit(1)
    main()

