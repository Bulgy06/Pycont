🚀 PyCont: System-Level Containerization with AI Sentinel

A lightweight container runtime built from scratch using Linux kernel primitives, enhanced with an AI-driven intrusion detection system.

📌 Overview

PyCont is a dual-engine containerization system that demonstrates how modern container runtimes (like Docker) work under the hood.

It combines:

🧠 Low-level systems programming (C)
🤖 Heuristic AI monitoring (Python)

The result is a secure, isolated, and self-defending container environment.

🏗️ Architecture
+---------------------------+
|     AI Sentinel (Python)  |
|  - Z-score anomaly detect |
|  - Freeze / Kill logic    |
+------------+--------------+
             |
             v
+---------------------------+
|  Container Engine (C)     |
|  - Namespaces (PID, UTS)  |
|  - Mount Isolation        |
|  - Cgroups v2 (memory)    |
+---------------------------+
⚙️ Features
🔒 Container Engine (adocker.c)
Process Isolation (PID namespace)
Network Isolation (Network namespace)
Filesystem Isolation (/proc mount)
Hostname virtualization
Memory limits using cgroups v2
🤖 AI Sentinel (sentinel.py)
Real-time memory monitoring
Z-score based anomaly detection
Adaptive response system:
🧊 Freeze (Cryo-Stasis) for suspicious activity
🔴 Kill for critical threats
Black-box forensic logging (incident_report.json)
🧠 How It Works
The container is created using clone() with namespace flags
A memory limit is enforced via cgroups
The AI Sentinel continuously monitors memory usage
Based on statistical deviation:
Condition	Action
Normal	Continue monitoring
Anomaly (Z > 3, >15MB)	Freeze container
Critical (>40MB)	Kill container
📂 Project Structure
.
├── adocker.c        # Container runtime (C)
├── sentinel.py      # AI monitoring system (Python)
├── incident_report.json (generated)
└── README.md
🛠️ Setup & Requirements
🔧 Prerequisites
Linux system (Ubuntu recommended)
Root access (sudo)
C compiler (gcc)
Python 3
⚠️ Important
Requires cgroups v2 enabled
Must be run as root
🚀 Usage
1️⃣ Compile the container engine
gcc adocker.c -o adocker
2️⃣ Run a container
sudo ./adocker run /bin/bash
3️⃣ Start AI Sentinel (in another terminal)
sudo python3 sentinel.py
🧪 Example Scenarios
✅ Isolation Test
Each container sees itself as PID 1
No visibility of host processes
🐌 Slow Memory Leak Attack
Sentinel detects anomaly using Z-score
Container is frozen for analysis
💣 Fork Bomb / Memory Spike
Memory exceeds threshold
Sentinel kills container instantly
📊 Sample Output
[AI SENTINEL] SUSPICIOUS ACTIVITY!
Freezing container for forensic analysis...

[AI SENTINEL] 🔴 CRITICAL EMERGENCY!
TERMINATING...
📜 Logging

All incidents are stored in:

incident_report.json

Example:

{
  "event": "THREAT_DETECTED",
  "memory_usage_mb": 42.1,
  "action_taken": "TERMINATED"
}
🎯 Key Concepts Demonstrated
Linux Namespaces (CLONE_NEWPID, CLONE_NEWNS, CLONE_NEWUTS)
Control Groups (cgroups v2)
Process isolation
Kernel-level resource enforcement
Statistical anomaly detection (Z-score)
Real-time intrusion response

🧩 Future Improvements
CPU and I/O limits
Network policy enforcement
Web dashboard for monitoring
ML-based anomaly detection (beyond Z-score)
Multi-container orchestration

📚 References
Linux Kernel Documentation (cgroups v2)
clone(2) man page
Python statistics module
Docker architecture concepts
⭐ Final Note

This project is designed to teach container internals + security from first principles.

If Docker is magic, PyCont shows you the trick.