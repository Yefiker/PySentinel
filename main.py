import json
import os
import sys
from datetime import datetime

from checks import DiskSpaceCheck, FolderSizeCheck, LargeFileCheck, FileAgeCheck
from config import load_config

HISTORY_FILE = "history.json"

COLORS = {
    "OK": "\033[32m",     # Green
    "WARN": "\033[33m",   # Yellow
    "FAIL": "\033[31m",   # Red
    "RESET": "\033[0m",   # Default
}


def build_checks(config):
    """Create a list of check objects from config settings."""
    checks = [
        DiskSpaceCheck(".", min_free_percent=config.get("min_free_percent", 20))
    ]

    max_folder_mb = config.get("max_folder_mb", 500)
    max_file_mb = config.get("max_file_mb", 100)
    max_age_days = config.get("max_age_days", 7)

    for folder in config.get("folders", ["."]):
        checks.append(FolderSizeCheck(folder, max_folder_mb=max_folder_mb))
        checks.append(LargeFileCheck(folder, max_file_mb=max_file_mb))
    for backup_folder in config.get("backup_folders", ["."]):
        checks.append(FileAgeCheck(backup_folder, max_age_days=max_age_days))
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

    # Keep only the last 50 runs
    history = history[-50:]

    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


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
        print(f"  {name:<25} : {count} failure(s)")
    print("=" * 55)


def main():

    if "--summary" in sys.argv:
        show_summary()
        return

    config = load_config()
    checks = build_checks(config)

    print(f"\n=== PySentinel Monitor | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===")
    results = []
    for check in checks:
        result = check.run()
        print_result(result)
        results.append(result)

    save_history(results)
    print(f"\nSaved run to {HISTORY_FILE}.")


if __name__ == "__main__":
    main()