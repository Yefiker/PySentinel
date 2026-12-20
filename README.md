# PySentinel: Automated Web Intelligence & System Monitor

A modular Python system-health and website-uptime monitoring tool built during the **SkillMe Python Internship**. PySentinel monitors disk space, folder sizes, file ages, and live website availability—with scheduled watch mode, consecutive-failure alerts, an auto-refreshing HTML/Flask dashboard, and automated `pytest` tests.

## Project Structure

- `main.py` — Main CLI entry point (runs checks, `watch` mode, `--summary`, `--report`, alerts, and HTML generation)
- `checks.py` — OOP `Check` base class with `DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck`, `FileAgeCheck`, and `WebsiteCheck`
- `config.py` — Loads thresholds, watched folders, and target URLs from `config.json`
- `config.json` — Configuration file for thresholds and monitored targets
- `app.py` — Tiny Flask server that serves `status.html` live at `http://127.0.0.1:5000`
- `test_pysentinel.py` — Automated `pytest` unit tests (with `unittest.mock.patch` for offline network testing)
- `history.json` — Stores up to the last 50 monitoring runs
- `uptime.csv` — Logs timestamped website status codes and response times
- `alerts.log` — Logs consecutive-failure `ALERT` and `RECOVERED` events
- `status.html` — Auto-refreshing HTML status dashboard
- `requirements.txt` — Project dependencies (`requests`, `pip-system-certs`, `pytest`, `flask`)
- `monitor.py` — Week 1 standalone system health snapshot script

## Quick Start & Commands

1. **Clone and enter the repository:**

   ```bash
   git clone https://github.com/Yefiker/PySentinel.git
   cd PySentinel
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Run PySentinel:**
   - Run all checks once: `python main.py`
   - Run scheduled watch mode (every 60s): `python main.py watch --every 60`
   - Serve live HTML dashboard with Flask: `python app.py` (then open `http://127.0.0.1:5000`)
   - View failure summary from `history.json`: `python main.py --summary`
   - View uptime % & avg response time from `uptime.csv`: `python main.py --report`
   - Run automated tests: `pytest -v`
   - Run Week 1 standalone snapshot: `python monitor.py`

## Configuration (`config.json`)

| Option             | Description                                               | Default |
| :----------------- | :-------------------------------------------------------- | :------ |
| `min_free_percent` | Minimum free disk space (%) before `FAIL`                 | `20`    |
| `max_folder_mb`    | Maximum watched folder size (MB) before `FAIL`            | `500`   |
| `max_file_mb`      | Maximum single file size (MB) before `FAIL`               | `100`   |
| `max_age_days`     | Maximum days since newest backup file before `WARN`       | `7`     |
| `folders`          | List of folders to monitor for size and largest file      | `["."]` |
| `backup_folders`   | List of backup folders to monitor for file age            | `["."]` |
| `timeout_seconds`  | HTTP request timeout in seconds                           | `5`     |
| `max_response_ms`  | Response time (ms) threshold before `WARN`                | `1500`  |
| `sites`            | List of URLs (or `{"url": ..., "expected": ...}` objects) | `[...]` |

---

## Weekly Milestones & Sample Outputs

### Week 1: System Health Snapshot (`monitor.py`)

**Features Added:**

- Standard-library (`os`, `shutil`, `datetime`) disk usage, recursive folder size (`os.walk`), and top 5 largest files
- Human-readable byte formatting (`B`, `KB`, `MB`, `GB`) and `PermissionError` handling
- **Stretch Goal:** File counts by extension (`.py`, `.js`, `.md`, etc.)
- Appends one-line timestamped summaries to `health_log.txt`

<details>
<summary>View Week 1 Terminal Output</summary>

```text
$ python monitor.py
Enter folder to scan (press Enter for current folder): ~/Downloads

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

</details>

---

### Week 2: Configurable Checks with Classes

**Features Added:**

- OOP `Check` base class with standardized `{'name', 'status', 'detail'}` results
- Subclasses: `DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck`
- **Stretch Goal:** `FileAgeCheck` to warn if a backup folder has no files newer than 7 days
- Externalized thresholds in `config.json` (loaded via `config.py`)
- ANSI colour-coded terminal output (`OK`, `WARN`, `FAIL`), `history.json` (last 50 runs), and `--summary`

<details>
<summary>View Week 2 Terminal Output</summary>

```text
$ python main.py

=== PySentinel Monitor | 2026-12-12 10:55:25 ===
[FAIL] Disk space (.): 235.37 GB free of 475.72 gb (49.5 % | min: 99%)
[FAIL] Folder Size (.): Total size: 72.8 KB (max: 0.001 MB)
[OK  ] Large File (.): Largest file: checks.cpython-313.pyc (7.5 KB) | max: 100 MB)

Saved run to history.json.

$ python main.py --summary

=== PySentinel Failure Summary (3 runs recorded) ===
  Disk space (.)            : 1 failure(s)
  Folder Size (.)           : 1 failure(s)
  Large File (.)            : 0 failure(s)
=======================================================
```

</details>

---

### Week 3: Website Uptime Checks with `requests`

**Features Added:**

- `WebsiteCheck` class using `requests.get(..., timeout=...)` for HTTP status codes (`2xx`, `4xx`, `5xx`) and response-time warnings
- Separate handling for `Timeout`, `ConnectionError`, and `RequestException` (survives offline/unreachable URLs without crashing)
- **Stretch Goal:** Optional keyword verification (`expected` word check inside page HTML)
- Logs website results to `uptime.csv` and generates per-site uptime % and average response time via `--report`

<details>
<summary>View Week 3 Terminal Output</summary>

```text
$ python main.py

=== PySentinel Monitor | 2026-12-19 16:36:23 ===
[OK  ] Disk space (.): 239.3 GB free of 475.72 gb (50.3 % | min: 20%)
[OK  ] Folder Size (.): Total size: 134.1 KB (max: 500 MB)
[OK  ] Large File (.): Largest file: checks.cpython-313.pyc (13.6 KB) | max: 100 MB)
[OK  ] File Age (.): Newest file is 0.0 days old (limit: 7 days)
[OK  ] Website (https://example.com): HTTP 200 | 139.7 ms
[OK  ] Website (https://www.python.org): HTTP 200 | 363.3 ms
[OK  ] Website (https://github.com): HTTP 200 | 816.6 ms
[OK  ] Website (https://httpbin.org/status/200): HTTP 200 | 562.3 ms
[FAIL] Website (https://httpbin.org/status/404): HTTP 404 | 554.9 ms
[FAIL] Website (https://this-site-does-not-exist-pysentinel.com): Connection failed (DNS error or unreachable)

Saved run to history.json and website results to uptime.csv.

$ python main.py --report

=== PySentinel Website Uptime Report ===
  https://example.com                              | Uptime:  83.3% (5/6) | Avg: 165.8 ms
  https://www.python.org                           | Uptime:  83.3% (5/6) | Avg: 353.7 ms
  https://github.com                               | Uptime:  83.3% (5/6) | Avg: 625.0 ms
  https://httpbin.org/status/200                   | Uptime:  66.7% (4/6) | Avg: 549.0 ms
  https://httpbin.org/status/404                   | Uptime:   0.0% (0/5) | Avg: 0.0 ms
  https://this-site-does-not-exist-pysentinel.com  | Uptime:   0.0% (0/5) | Avg: 0.0 ms
=====================================================================================
```

</details>

---

### Week 4: Scheduled Monitoring, Alerts, Tests & Flask Dashboard

**Features Added:**

- **Scheduled Watch Mode:** `python main.py watch --every 60` runs checks in a loop, reloads `config.json` each round, and exits cleanly on `Ctrl+C` (`KeyboardInterrupt`)
- **Smart Alerting & Recovery:** Tracks consecutive failures per check—fires `ALERT` only after **2 failures in a row** (terminal + `alerts.log`) and logs `RECOVERED` when `OK` again
- **Auto-Refreshing Status Page:** Generates `status.html` with `<meta http-equiv="refresh">` and colour-coded status badges
- **Stretch Goal (Flask App):** `app.py` serves `status.html` live at `http://127.0.0.1:5000`
- **Automated `pytest` Suite:** 5 passing unit tests in `test_pysentinel.py` covering threshold logic, alert/recovery counters, uptime report math, and mocked `WebsiteCheck` failures using `unittest.mock.patch` (zero real network calls)

<details>
<summary>View Week 4 Watch Mode & Pytest Output</summary>

```text
$ python main.py watch --every 5
Starting PySentinel watch mode (every 5s). Press Ctrl+C to stop.

--- Watch Round #5 ---
...
[FAIL] Website (https://broken-demo-site.test): Connection failed (DNS error or unreachable)
Updated history.json, uptime.csv, and status.html.
Sleeping 5s...

--- Watch Round #6 ---
...
[FAIL] Website (https://broken-demo-site.test): Connection failed (DNS error or unreachable)
2026-12-20 15:52:27 | ALERT: Website (https://broken-demo-site.test) failed 2 times in a row (Connection failed (DNS error or unreachable))
Updated history.json, uptime.csv, and status.html.
Sleeping 5s...

[PySentinel] Watch mode stopped cleanly. Goodbye!
```

```text
$ pytest -v
collected 5 items

test_pysentinel.py::test_folder_size_threshold_ok_and_fail PASSED                    [ 20%]
test_pysentinel.py::test_alert_counter_fires_after_two_failures_and_recovers PASSED  [ 40%]
test_pysentinel.py::test_uptime_report_maths PASSED                                  [ 60%]
test_pysentinel.py::test_website_check_timeout_mocked PASSED                         [ 80%]
test_pysentinel.py::test_website_check_500_mocked PASSED                             [100%]

====================== 5 passed in 0.41s =======================
```

</details>
