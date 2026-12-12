# PySentinel – System Health Snapshot (Week 1)

A lightweight Python system health monitor built using only the Python standard library (`os`, `shutil`, and `datetime`).

## Project Structure

- `main.py` — Main entry point: runs configured checks, prints ANSI colour-coded results, logs history, and supports `--summary`
- `checks.py` — OOP `Check` base class with `DiskSpaceCheck`, `FolderSizeCheck`, and `LargeFileCheck` subclasses
- `config.py` — Loads monitoring thresholds and target folders from `config.json`
- `config.json` — Configurable thresholds (`min_free_percent`, `max_folder_mb`, `max_file_mb`, `folders`)
- `history.json` — Stores up to the last 50 monitoring runs
- `monitor.py` — Week 1 standalone system health snapshot script

## Features

- **Disk Usage:** Reports total, used, and free disk space in GB and percentage.
- **Folder Size:** Recursively calculates the total size of any selected folder using `os.walk()`, safely skipping restricted files (`PermissionError`).
- **Top 5 Largest Files:** Finds and displays the 5 biggest files in human-readable units (`B`, `KB`, `MB`, `GB`).
- **Extension Counter (Stretch Goal):** Counts files by extension (e.g., `.py`, `.txt`, `.md`).
- **Interactive & Resilient:** Prompts for a folder path (defaults to the current folder on Enter) and shows a friendly message if the folder does not exist.
- **Persistent Logging:** Appends a timestamped one-line summary to `health_log.txt` on every run.

## Week 2: Configurable Checks with Classes (Current)

## Features

- **OOP Architecture:** Base `Check` class with standardized `{'name', 'status', 'detail'}` results and reusable subclasses.
- **JSON Configuration:** Change thresholds and watched folders in `config.json` without editing Python code.
- **Colour-Coded Status:** Prints clear `OK` (Green), `WARN` (Yellow), and `FAIL` (Red) statuses using ANSI colour codes.
- **Run History & Summary:** Saves the last 50 runs to `history.json` and summarizes per-check failures with `--summary`.
- **Added FileAgeCheck:** To check if chosen backup folder has no files newer than 7 days.

## How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/Yefiker/PySentinel.git
   cd PySentinel
   ```
2. Run all configureed checks
   ```bash
   python main.py
   ```
   Run the script:
3. ```bash
   python monitor.py
   ```
4. Enter a folder path when prompted, or press **Enter** to scan the current folder.
5. View the failure summary from history.json:
   ```bash
   python main.py --summary
   ```

## Sample Output

```text
Yefiker Bisrat@LAPTOP-HDFRP776 MINGW64 ~/OneDrive/Documents/PySentinel (main)
$ python main.py

=== PySentinel Monitor | 2026-12-12 10:53:39 ===
[OK ] Disk space (.): 235.37 GB free of 475.72 gb (49.5 % | min: 20%)
[OK ] Folder Size (.): Total size: 72.3 KB (max: 500 MB)
[OK ] Large File (.): Largest file: checks.cpython-313.pyc (7.5 KB) | max: 100 MB)

Saved run to history.json.

Yefiker Bisrat@LAPTOP-HDFRP776 MINGW64 ~/OneDrive/Documents/PySentinel (main)
$ python main.py

=== PySentinel Monitor | 2026-12-12 10:55:25 ===
[FAIL] Disk space (.): 235.37 GB free of 475.72 gb (49.5 % | min: 99%)
[FAIL] Folder Size (.): Total size: 72.8 KB (max: 0.001 MB)
[OK ] Large File (.): Largest file: checks.cpython-313.pyc (7.5 KB) | max: 100 MB)

Saved run to history.json.

Yefiker Bisrat@LAPTOP-HDFRP776 MINGW64 ~/OneDrive/Documents/PySentinel (main)
$ python main.py

=== PySentinel Monitor | 2026-12-12 10:56:00 ===
[OK ] Disk space (.): 235.37 GB free of 475.72 gb (49.5 % | min: 20%)
[OK ] Folder Size (.): Total size: 73.3 KB (max: 500 MB)
[OK ] Large File (.): Largest file: checks.cpython-313.pyc (7.5 KB) | max: 100 MB)

Saved run to history.json.

Yefiker Bisrat@LAPTOP-HDFRP776 MINGW64 ~/OneDrive/Documents/PySentinel (main)
$ python main.py --summary

=== PySentinel Failure Summary (3 runs recorded) ===
Disk space (.) : 1 failure(s)
Folder Size (.) : 1 failure(s)
Large File (.) : 0 failure(s)
=======================================================

Yefiker Bisrat@LAPTOP-HDFRP776 MINGW64 ~/OneDrive/Documents/PySentinel (main)
$ python main.py

=== PySentinel Monitor | 2026-12-12 10:59:49 ===
[OK ] Disk space (.): 235.36 GB free of 475.72 gb (49.5 % | min: 20%)
[OK ] Folder Size (.): Total size: 73.8 KB (max: 500 MB)
[OK ] Large File (.): Largest file: checks.cpython-313.pyc (7.5 KB) | max: 100 MB)

Saved run to history.json.

Yefiker Bisrat@LAPTOP-HDFRP776 MINGW64 ~/OneDrive/Documents/PySentinel (main)
$ python monitor.py
Enter folder to scan (press Enter for current folder):~/Downloads

=======================================================
 PySentinel System Health Report  |  2026-12-12 11:35:08
=======================================================
Scanned Folder : C:\Users\Yefiker Bisrat\Downloads
Disk Space     : Total: 475.72 GB | Used: 240.44 GB | Free: 235.28 GB (49.5%)
Folder Size    : 12.2 GB

Top 5 Largest Files:
      1.7 GB  |  C:\Users\Yefiker Bisrat/Downloads\flutter_windows_3.41.7-stable.zip
      1.3 GB  |  C:\Users\Yefiker Bisrat/Downloads\android-studio-panda4-patch1-windows.exe
    598.7 MB  |  C:\Users\Yefiker Bisrat/Downloads\Docker Desktop Installer.exe
    540.2 MB  |  C:\Users\Yefiker Bisrat/Downloads\Telegram Desktop\perfume_shop.zip
    399.6 MB  |  C:\Users\Yefiker Bisrat/Downloads\postgresql-18.7-3-windows-x64.exe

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
