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


print("--- Testing disk_usage('.') ---")
total, used, free = disk_usage(".")
print(f"Total: {total} GB")
print(f"Used: {used} GB")
print(f"Free: {free} GB")

print("\n -- Testing human_size() ---")
print("500 bytes     ->", human_size(500))
print("1024 bytes     ->", human_size(1024))
print("5242880 bytes     ->", human_size(5242880))
print("3000000000 Bytes     ->", human_size(3000000000))
