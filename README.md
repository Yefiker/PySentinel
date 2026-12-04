# PySentinel – System Health Snapshot (Week 1)

A lightweight Python system health monitor built using only the Python standard library (`os`, `shutil`, `datetime`).

## Features

- Reports total, used, and free disk space in GB
- Calculates total size of any selected folder (with `PermissionError` handling)
- Lists the top 5 largest files in human-readable units (B, KB, MB, GB)
- Logs a timestamped one-line summary to `health_log.txt` on every run

## How to Run

1. Clone this repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/PySentinel.git
   cd PySentinel
   ```
