# PySentinel – System Health Snapshot (Week 1)

A lightweight Python system health monitor built using only the Python standard library (`os`, `shutil`, and `datetime`).

## Features

- **Disk Usage:** Reports total, used, and free disk space in GB and percentage.
- **Folder Size:** Recursively calculates the total size of any selected folder using `os.walk()`, safely skipping restricted files (`PermissionError`).
- **Top 5 Largest Files:** Finds and displays the 5 biggest files in human-readable units (`B`, `KB`, `MB`, `GB`).
- **Extension Counter (Stretch Goal):** Counts files by extension (e.g., `.py`, `.txt`, `.md`).
- **Interactive & Resilient:** Prompts for a folder path (defaults to the current folder on Enter) and shows a friendly message if the folder does not exist.
- **Persistent Logging:** Appends a timestamped one-line summary to `health_log.txt` on every run.

## How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/Yefiker/PySentinel.git
   cd PySentinel
   ```
2. Run the script:
   ```bash
   python monitor.py
   ```
3. Enter a folder path when prompted, or press **Enter** to scan the current folder.

## Sample Output

```text
Yefiker Bisrat@LAPTOP-HDFRP776 MINGW64 ~/OneDrive/Documents/PySentinel (main)
$ python monitor.py
Enter folder to scan (press Enter for current folder):~/Downloads

=======================================================
 PySentinel System Health Report  |  2026-12-04 21:07:21
=======================================================
Scanned Folder : C:\Users\Yefiker Bisrat\Downloads
Disk Space     : Total: 475.72 GB | Used: 225.6 GB | Free: 250.12 GB (52.6%)
Folder Size    : 11.8 GB

Top 5 Largest Files:
      1.7 GB  |  C:\Users\Yefiker Bisrat/Downloads\flutter_windows_3.41.7-stable.zip
      1.3 GB  |  C:\Users\Yefiker Bisrat/Downloads\android-studio-panda4-patch1-windows.exe
    598.7 MB  |  C:\Users\Yefiker Bisrat/Downloads\Docker Desktop Installer.exe
    540.2 MB  |  C:\Users\Yefiker Bisrat/Downloads\Telegram Desktop\perfume_shop.zip
    352.2 MB  |  C:\Users\Yefiker Bisrat/Downloads\mysql-installer-community-8.0.41.0.msi

File Counts by Extension (Top 10):
  51154 .js
   9007 .ts
   5649 .json
   4932 .md
   4754 .map
   4191 No Extension
   2889 .h
   2120 .rst
   1891 .py
   1438 .cmake
=======================================================
summary saved to health_log.txt

```
