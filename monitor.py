import os
import shutil
from datetime import datetime


def disk_usage(path):
    """ Return (total, used, free) disk space in GB for the given path."""
    usage = shutil.disk_usage(path)
    gb = 1024 ** 3

    total_gb = round(usage.total / gb, 2)
    used_gb = round(usage.used / gb, 2)
    free_gb = round(usage.free / gb, 2)

    return total_gb, used_gb, free_gb

def human_size(num_bytes):
    """ Convert raw bytes into human-readable string (e.g., 5.0MB)."""

    for unit in ["B", "KB", "MB", "GB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.1f} {unit}"
        num_bytes = num_bytes / 1024

    # if it is 1024 GB or larger, return it in TB
    return f"{num_bytes:.1f} TB"

def folder_size(path):
    """ Walk through a folder and return the total size of all files in bytes. """
    total_bytes = 0

    for root, dirs, files in os.walk(path):
        for name in files:
            full_path = os.path.join(root, name)
            try:
                total_bytes += os.path.getsize(full_path)
            except (PermissionError, FileNotFoundError):
                pass # skip locked or temporary files instead of crashing
    return total_bytes

def largest_files(path, n):
    """Return the n largest files in path as a list of (size, filepath) tuples."""
    files_list = []

    for root, dirs, files in os.walk(path):
        for name in files:
            full_path = os.path.join(root, name)
            try:
                size = os.path.getsize(full_path)
                files_list.append((size, full_path))
            except (PermissionError, FileNotFoundError):
                pass

    sorted_files = sorted(files_list, reverse=True)
    return sorted_files[:n]

def count_extensions(path):
    """ Count how many files exist for each file extension in path."""
    ext_counts = {}

    for root, dirs, files in os.walk(path):
        for name in files:
            base, ext = os.path.splitext(name)
            ext = ext.lower() if ext else "No Extension"
            ext_counts[ext] = ext_counts.get(ext, 0) + 1
    return ext_counts
    
def main():
    target = input("Enter folder to scan (press Enter for current folder):").strip()
    if target == "":
        target = "."

    target = os.path.expanduser(target) #expan ~ incase user enter something like ~/Downloads

    if not os.path.isdir(target):
        print(f"\n[Error] The folder '{target}' does not exist. Please check the path and try again.")
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_gb, used_gb, free_gb = disk_usage(target)
    free_percent = round((free_gb / total_gb) * 100, 1) if total_gb > 0 else 0.0

    scanned_bytes = folder_size(target)
    scanned_size = human_size(scanned_bytes)
    top_files = largest_files(target, 5)
    ext_counts = count_extensions(target)

    print("\n" + "=" * 55)
    print(f" PySentinel System Health Report  |  {timestamp}")
    print("=" * 55)
    print(f"Scanned Folder : {os.path.abspath(target)}")
    print(f"Disk Space     : Total: {total_gb} GB | Used: {used_gb} GB | Free: {free_gb} GB ({free_percent}%)")
    print(f"Folder Size    : {scanned_size}")
    print("\nTop 5 Largest Files:")

    if not top_files:
        print("No files found in the specified folder.")
    else:
        for size, filepath in top_files:
            print(f"  {human_size(size):>10}  |  {filepath}")

    print("\nFile Counts by Extension (Top 10):")
    if not ext_counts:
            print(" No files found.")
    else:
        sorted_ext_counts = sorted(ext_counts.items(), key=lambda item: item[1], reverse=True)
        for ext, count in sorted_ext_counts[:10]:
            print(f"  {count:>5} {ext}")
    print("=" * 55)

    log_line = f"{timestamp} | Free Disk: {free_percent}% | Folder Size: {scanned_size} | Path: {os.path.abspath(target)}\n"
    with open("health_log.txt", "a", encoding="utf-8") as log_file:
        log_file.write(log_line)

    print("summary saved to health_log.txt\n")

if __name__ == "__main__":
    main()
