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

print("--- Testing disk_usage('.') ---")
current_size = folder_size(".")
print("PySentinel folder size:", human_size(current_size))

document_path = os.path.expanduser("~/Documents")
document_size = folder_size(document_path)
print("Documents path:", document_path)
print("Documents size:", human_size(document_size))

total, used, free = disk_usage(".")
print(f"Total: {total} GB")
print(f"Used: {used} GB")
print(f"Free: {free} GB")

print("\n -- Testing human_size() ---")
print("500 bytes     ->", human_size(500))
print("1024 bytes     ->", human_size(1024))
print("5242880 bytes     ->", human_size(5242880))
print("3000000000 Bytes     ->", human_size(3000000000))

# --- Testing Day 4 Function ---
print("\n--- Testing largest_files() (Top 5 in Documents) ---")
top_files = largest_files(document_path, 5)

for size, filepath in top_files:
    print(f"{human_size(size):>10}  |  {filepath}")
