import os
import shutil

def human_size(num_bytes):
    """Convert raw bytes into a human-readable string (e.g., 5.0MB)."""
    for unit in ["B", "KB", "MB", "GB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.1f} {unit}"
        num_bytes = num_bytes / 1024
    return f"{num_bytes:.1f} TB"


class Check:
    """Base class for all PySentinel health checks."""

    def __init__(self, name):
        self.name = name

    def make_result(self, status, detail):
        """Return a standardized result dictionary for every check."""
        return {
            "name": self.name,
            "status": status,
            "detail": detail,
        }

    def run(self):
        """Run the check and return a result dictionary. Subclasses must override this."""
        raise NotImplementedError("Subclasses must implement their own run() method.")

class DiskSpaceCheck(Check):
    """Check free disk space on the drive containing path."""

    def __init__(self, path="."):
        super().__init__(f"Disk space ({path})")
        self.path = os.path.expanduser(path)

    def run(self):
        if not os.path.isdir(self.path):
            return self.make_result("FAIL", f"Path not found: {self.path}")

        usage = shutil.disk_usage(self.path)
        gb = 1024 ** 3
        total_gb = round(usage.total / gb, 2)
        free_gb = round(usage.free / gb, 2)
        free_percent = round((usage.free / usage.total) * 100, 1)

        return self.make_result("OK", f"{free_gb} GB free of {total_gb} GB ({free_percent}%)")


class FolderSizeCheck(Check):
    """Check total size of all files inside a folder."""

    def __init__(self, path="."):
        super().__init__(f"Folder Size ({path})")
        self.path = os.path.expanduser(path)

    def run(self):
        if not os.path.isdir(self.path):
            return self.make_result("FAIL", f"Path not found: {self.path}")


        total_bytes = 0
        for root, dirs, files in os.walk(self.path):
            for name in files:
                full_path = os.path.join(root, name)
                try:
                    total_bytes += os.path.getsize(full_path)
                except (PermissionError, FileNotFoundError):
                    pass
            return self.make_result("OK", f"Total size: {human_size(total_bytes)}")


class LargeFileCheck(Check):
    """Find the largest file inside a folder."""

    def __init__(self, path="."):
        super().__init__(f"Large File ({path})")
        self.path = os.path.expanduser(path)

    def run(self):
        if not os.path.isdir(self.path):
            return self.make_result("FAIL", f"Path not found: {self.path}")

        files_list = []
        for root, dirs, files in os.walk(self.path):
            for name in files:
                full_path = os.path.join(root, name)
                try:
                    size = os.path.getsize(full_path)
                    files_list.append((size, full_path))
                except (PermissionError, FileNotFoundError):
                    pass

        if not files_list:
            return self.make_result("OK", "No files found in folder.")

        largest_size, largest_path = sorted(files_list, reverse=True)[0]
        filename = os.path.basename(largest_path)
        return self.make_result("OK", f"largest: {filename} ({human_size(largest_size)})")

if __name__ == "__main__":
    sample = Check("Test check")
    print("Check name:", sample.name)
    print("Sample result dict:", sample.make_result("OK", "Everything is working"))

    checks = [
            DiskSpaceCheck("."),
            FolderSizeCheck("."),
            LargeFileCheck(".")
        ]
    for check in checks:
        print(check.run())