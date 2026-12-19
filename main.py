import csv
import json
import os
import sys
from datetime import datetime

from checks import (
    DiskSpaceCheck,
    FileAgeCheck,
    FolderSizeCheck,
    LargeFileCheck,
    WebsiteCheck,
)
from config import load_config

HISTORY_FILE = "history.json"
UPTIME_FILE = "uptime.csv"

COLORS = {
    "OK": "\033[32m",     # Standard Green
    "WARN": "\033[33m",   # Standard Yellow
    "FAIL": "\033[31m",   # Standard Red
    "RESET": "\033[0m",   # Default
}


def build_checks(config):
    """Create a list of system and website check objects from config settings."""
    checks = [
        DiskSpaceCheck(".", min_free_percent=config.get("min_free_percent", 20))
    ]

    max_folder_mb = config.get("max_folder_mb", 500)
    max_file_mb = config.get("max_file_mb", 100)

    for folder in config.get("folders", ["."]):
        checks.append(FolderSizeCheck(folder, max_folder_mb=max_folder_mb))
        checks.append(LargeFileCheck(folder, max_file_mb=max_file_mb))

    max_age_days = config.get("max_age_days", 7)
    for backup_folder in config.get("backup_folders", ["."]):
        checks.append(FileAgeCheck(backup_folder, max_age_days=max_age_days))

    timeout = config.get("timeout_seconds", 5)
    max_response_ms = config.get("max_response_ms", 1500)
    for site in config.get("sites", []):
        if isinstance(site, dict):
            url = site["url"]
            expected = site.get("expected")
        else:
            url = site
            expected = None
        checks.append(WebsiteCheck(url, timeout=timeout, max_response_ms=max_response_ms, expected_word=expected))
    return checks


def print_result(result):
    """Print one colour-coded line for a check result."""
    status = result["status"]
    color = COLORS.get(status, COLORS["RESET"])
    reset = COLORS["RESET"]
    print(f"{color}[{status:<4}]{reset} {result['name']}: {result['detail']}")


def load_history(path=HISTORY_FILE):
    """Load saved runs from history.json, or return an empty list."""
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_history(results, path=HISTORY_FILE):
    """Append this run's results to history.json, keeping only the last 50 runs."""
    history = load_history(path)
    history.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
    })
    history = history[-50:]

    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def log_uptime(timestamp, check, result, path=UPTIME_FILE):
    """Append a single website check result to uptime.csv."""
    file_exists = os.path.exists(path) and os.path.getsize(path) > 0

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "url", "status_code", "response_ms", "status"])
        writer.writerow([
            timestamp,
            check.url,
            check.last_status_code,
            check.last_response_ms,
            result["status"],
        ])


def calculate_uptime_stats(rows):
    """Compute uptime % and average response ms per URL from CSV rows."""
    stats = {}

    for row in rows:
        url = row["url"]
        status = row["status"]
        response_ms = float(row["response_ms"])

        if url not in stats:
            stats[url] = {"total": 0, "up": 0, "total_ms": 0.0}

        stats[url]["total"] += 1
        if status in ("OK", "WARN"):
            stats[url]["up"] += 1
            stats[url]["total_ms"] += response_ms

    report = {}
    for url, data in stats.items():
        uptime_pct = round((data["up"] / data["total"]) * 100, 1) if data["total"] > 0 else 0.0
        avg_ms = round(data["total_ms"] / data["up"], 1) if data["up"] > 0 else 0.0
        report[url] = {
            "total": data["total"],
            "up": data["up"],
            "uptime_percent": uptime_pct,
            "avg_ms": avg_ms,
        }

    return report


def show_uptime_report(path=UPTIME_FILE):
    """Read uptime.csv and print uptime percentage and average response time per site."""
    if not os.path.exists(path):
        print("No uptime data found yet. Run 'python main.py' first.")
        return

    with open(path, "r", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        print("uptime.csv is empty.")
        return

    report = calculate_uptime_stats(rows)
    print("\n=== PySentinel Website Uptime Report ===")
    for url, info in report.items():
        print(
            f"  {url:<48} | Uptime: {info['uptime_percent']:>5}% "
            f"({info['up']}/{info['total']}) | Avg: {info['avg_ms']} ms"
        )
    print("=" * 85)


def show_summary(path=HISTORY_FILE):
    """Read history.json and print how many times each check failed."""
    history = load_history(path)
    if not history:
        print("No history found yet. Run 'python main.py' first.")
        return

    fail_counts = {}
    for run in history:
        for res in run["results"]:
            name = res["name"]
            if name not in fail_counts:
                fail_counts[name] = 0
            if res["status"] == "FAIL":
                fail_counts[name] += 1

    print(f"\n=== PySentinel Failure Summary ({len(history)} runs recorded) ===")
    for name, count in fail_counts.items():
        print(f"  {name:<48} : {count} failure(s)")
    print("=" * 65)


def main():
    if "--summary" in sys.argv:
        show_summary()
        return

    if "--report" in sys.argv:
        show_uptime_report()
        return

    config = load_config()
    checks = build_checks(config)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"\n=== PySentinel Monitor | {timestamp} ===")
    results = []
    for check in checks:
        result = check.run()
        print_result(result)
        results.append(result)

        if isinstance(check, WebsiteCheck):
            log_uptime(timestamp, check, result)

    save_history(results)
    print(f"\nSaved run to {HISTORY_FILE} and website results to {UPTIME_FILE}.")


if __name__ == "__main__":
    main()