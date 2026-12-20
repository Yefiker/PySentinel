# import os
# import shutil
# import time
# import requests

# def human_size(num_bytes):
#     """Convert raw bytes into a human-readable string (e.g., 5.0MB)."""
#     for unit in ["B", "KB", "MB", "GB"]:
#         if num_bytes < 1024:
#             return f"{num_bytes:.1f} {unit}"
#         num_bytes = num_bytes / 1024
#     return f"{num_bytes:.1f} TB"


# class Check:
#     """Base class for all PySentinel health checks."""

#     def __init__(self, name):
#         self.name = name

#     def make_result(self, status, detail):
#         """Return a standardized result dictionary for every check."""
#         return {
#             "name": self.name,
#             "status": status,
#             "detail": detail,
#         }

#     def run(self):
#         """Run the check and return a result dictionary. Subclasses must override this."""
#         raise NotImplementedError("Subclasses must implement their own run() method.")

# class DiskSpaceCheck(Check):
#     """Check free disk space on the drive containing path."""

#     def __init__(self, path=".", min_free_percent=20):
#         super().__init__(f"Disk space ({path})")
#         self.path = os.path.expanduser(path)
#         self.min_free_percent = min_free_percent

#     def run(self):
#         if not os.path.isdir(self.path):
#             return self.make_result("FAIL", f"Path not found: {self.path}")

#         usage = shutil.disk_usage(self.path)
#         gb = 1024 ** 3
#         total_gb = round(usage.total / gb, 2)
#         free_gb = round(usage.free / gb, 2)
#         free_percent = round((usage.free / usage.total) * 100, 1)

#         if free_percent < self.min_free_percent:
#             status = "FAIL"
#         elif free_percent < self.min_free_percent + 10:
#             status = "WARN"
#         else:
#             status = "OK"

#         detail = f"{free_gb} GB free of {total_gb} gb ({free_percent} % | min: {self.min_free_percent}%)"
#         return self.make_result(status, detail)


# class FolderSizeCheck(Check):
#     """Check total size of all files inside a folder."""

#     def __init__(self, path=".", max_folder_mb=500):
#         super().__init__(f"Folder Size ({path})")
#         self.path = os.path.expanduser(path)
#         self.max_folder_mb = max_folder_mb
#     def run(self):
#         if not os.path.isdir(self.path):
#             return self.make_result("FAIL", f"Path not found: {self.path}")


#         total_bytes = 0
#         for root, dirs, files in os.walk(self.path):
#             for name in files:
#                 full_path = os.path.join(root, name)
#                 try:
#                     total_bytes += os.path.getsize(full_path)
#                 except (PermissionError, FileNotFoundError):
#                     pass

#         folder_mb = total_bytes / (1024 ** 2)

#         if folder_mb > self.max_folder_mb:
#             status = "FAIL"
#         elif folder_mb > self.max_folder_mb * 0.8:
#             status = "WARN"
#         else:
#             status = "OK"

#         detail = f"Total size: {human_size(total_bytes)} (max: {self.max_folder_mb} MB)"
#         return self.make_result(status, detail)


# class LargeFileCheck(Check):
#     """Find the largest file inside a folder."""

#     def __init__(self, path=".", max_file_mb=100):
#         super().__init__(f"Large File ({path})")
#         self.path = os.path.expanduser(path)
#         self.max_file_mb = max_file_mb

#     def run(self):
#         if not os.path.isdir(self.path):
#             return self.make_result("FAIL", f"Path not found: {self.path}")

#         files_list = []
#         for root, dirs, files in os.walk(self.path):
#             for name in files:
#                 full_path = os.path.join(root, name)
#                 try:
#                     size = os.path.getsize(full_path)
#                     files_list.append((size, full_path))
#                 except (PermissionError, FileNotFoundError):
#                     pass

#         if not files_list:
#             return self.make_result("OK", "No files found in folder.")

#         largest_size, largest_path = sorted(files_list, reverse=True)[0]
#         largest_mb = largest_size / (1024 ** 2)
#         filename = os.path.basename(largest_path)

#         if largest_mb > self.max_file_mb:
#             status = "FAIL"
#         elif largest_mb > self.max_file_mb * 0.8:
#             status = "WARN"
#         else:
#             status = "OK"

#         detail = f"Largest file: {filename} ({human_size(largest_size)}) | max: {self.max_file_mb} MB)"
#         return self.make_result(status, detail)

# class FileAgeCheck(Check):
#     """Warn if a backup folder has no files newer than max_age_days."""

#     def __init__(self, path=".", max_age_days=7):
#         super().__init__(f"File Age ({path})")
#         self.path = os.path.expanduser(path)
#         self.max_age_days = max_age_days

#     def run(self):
#         if not os.path.isdir(self.path):
#             return self.make_result("FAIL", f"Path not found: {self.path}")

#         newest_mtime = None
#         for root, dirs, files in os.walk(self.path):
#             for name in files:
#                 full_path = os.path.join(root, name)
#                 try:
#                     mtime = os.path.getmtime(full_path)
#                     if newest_mtime is None or mtime > newest_mtime:
#                         newest_mtime = mtime
#                 except (PermissionError, FileNotFoundError):
#                     pass

#         if newest_mtime is None:
#             return self.make_result("WARN", "No files found in backup folder")

#         age_days = max(0.0, (time.time() - newest_mtime) / 86400)

#         if age_days > self.max_age_days:
#             status = "WARN"
#             detail = f"No files newer than {self.max_age_days} days (newest: {age_days:.1f} days old)"
#         else:
#             status = "OK"
#             detail = f"Newest file is {age_days:.1f} days old (limit: {self.max_age_days} days)"

#         return self.make_result(status, detail)

# class WebsiteCheck(Check):
#     """Check if a website responds with 2xx, measures speed, and optionally checks page content."""

#     def __init__(self, url, timeout=5, max_response_ms=1500, expected_word=None):
#         super().__init__(f"Website ({url})")
#         self.url = url
#         self.timeout = timeout
#         self.max_response_ms = max_response_ms
#         self.expected_word = expected_word
#         self.last_status_code = "ERR"
#         self.last_response_ms = 0.0

#     def run(self):
#         try:
#             start_time = time.perf_counter()
#             try:
#                 with request.urlopen(self.url, timeout=self.timeout) as response:
#                     status_code = response.status
#                     content = response.read()
#                     charset = response.headers.get_content_charset() or "utf-8"
#             except error.HTTPError as response:
#                 status_code = response.code
#                 content = response.read()
#                 charset = response.headers.get_content_charset() or "utf-8"

#             response_ms = round((time.perf_counter() - start_time) * 1000, 1)
#             response_text = content.decode(charset, errors="replace")

#             self.last_status_code = status_code
#             self.last_response_ms = response_ms

#             if 200 <= status_code < 300:
#                 # Stretch Goal: Verify expected word appears in page content
#                 if self.expected_word and self.expected_word.lower() not in response_text.lower():
#                     return self.make_result(
#                         "FAIL",
#                         f"HTTP {status_code} | Missing expected word '{self.expected_word}'",
#                     )

#                 if response_ms > self.max_response_ms:
#                     return self.make_result(
#                         "WARN",
#                         f"HTTP {status_code} | Slow response: {response_ms} ms (limit: {self.max_response_ms} ms)",
#                     )
#                 return self.make_result("OK", f"HTTP {status_code} | {response_ms} ms")

#             return self.make_result("FAIL", f"HTTP {status_code} | {response_ms} ms")

#         except TimeoutError:
#             self.last_status_code = "TIMEOUT"
#             self.last_response_ms = 0.0
#             return self.make_result("FAIL", f"Request timed out after {self.timeout}s")

#         except urllib.error.URLError as e:
#             self.last_status_code = "CONN_ERR"
#             self.last_response_ms = 0.0
#             if isinstance(e.reason, TimeoutError):
#                 self.last_status_code = "TIMEOUT"
#                 return self.make_result("FAIL", f"Request timed out after {self.timeout}s")
#             return self.make_result("FAIL", "Connection failed (DNS error or unreachable)")

#         except OSError as e:
#             self.last_status_code = "ERR"
#             self.last_response_ms = 0.0
#             return self.make_result("FAIL", f"Request error: {e}")

# if __name__ == "__main__":
#     # sample = Check("Test check")
#     # print("Check name:", sample.name)
#     # print("Sample result dict:", sample.make_result("OK", "Everything is working"))

#     checks = [
#             DiskSpaceCheck(".", min_free_percent=20),
#             FolderSizeCheck(".", max_folder_mb=500),
#             LargeFileCheck(".", max_file_mb=100)
#         ]
#     for check in checks:
#         print(check.run())


import os
import shutil
import time
import requests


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

    def __init__(self, path=".", min_free_percent=20):
        super().__init__(f"Disk space ({path})")
        self.path = os.path.expanduser(path)
        self.min_free_percent = min_free_percent

    def run(self):
        if not os.path.isdir(self.path):
            return self.make_result("FAIL", f"Path not found: {self.path}")

        usage = shutil.disk_usage(self.path)
        gb = 1024 ** 3
        total_gb = round(usage.total / gb, 2)
        free_gb = round(usage.free / gb, 2)
        free_percent = round((usage.free / usage.total) * 100, 1)

        if free_percent < self.min_free_percent:
            status = "FAIL"
        elif free_percent < self.min_free_percent + 10:
            status = "WARN"
        else:
            status = "OK"

        detail = f"{free_gb} GB free of {total_gb} gb ({free_percent} % | min: {self.min_free_percent}%)"
        return self.make_result(status, detail)


class FolderSizeCheck(Check):
    """Check total size of all files inside a folder."""

    def __init__(self, path=".", max_folder_mb=500):
        super().__init__(f"Folder Size ({path})")
        self.path = os.path.expanduser(path)
        self.max_folder_mb = max_folder_mb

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

        folder_mb = total_bytes / (1024 ** 2)

        if folder_mb > self.max_folder_mb:
            status = "FAIL"
        elif folder_mb > self.max_folder_mb * 0.8:
            status = "WARN"
        else:
            status = "OK"

        detail = f"Total size: {human_size(total_bytes)} (max: {self.max_folder_mb} MB)"
        return self.make_result(status, detail)


class LargeFileCheck(Check):
    """Find the largest file inside a folder."""

    def __init__(self, path=".", max_file_mb=100):
        super().__init__(f"Large File ({path})")
        self.path = os.path.expanduser(path)
        self.max_file_mb = max_file_mb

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
        largest_mb = largest_size / (1024 ** 2)
        filename = os.path.basename(largest_path)

        if largest_mb > self.max_file_mb:
            status = "FAIL"
        elif largest_mb > self.max_file_mb * 0.8:
            status = "WARN"
        else:
            status = "OK"

        detail = f"Largest file: {filename} ({human_size(largest_size)}) | max: {self.max_file_mb} MB)"
        return self.make_result(status, detail)


class FileAgeCheck(Check):
    """Warn if a backup folder has no files newer than max_age_days."""

    def __init__(self, path=".", max_age_days=7):
        super().__init__(f"File Age ({path})")
        self.path = os.path.expanduser(path)
        self.max_age_days = max_age_days

    def run(self):
        if not os.path.isdir(self.path):
            return self.make_result("FAIL", f"Path not found: {self.path}")

        newest_mtime = None
        for root, dirs, files in os.walk(self.path):
            for name in files:
                full_path = os.path.join(root, name)
                try:
                    mtime = os.path.getmtime(full_path)
                    if newest_mtime is None or mtime > newest_mtime:
                        newest_mtime = mtime
                except (PermissionError, FileNotFoundError):
                    pass

        if newest_mtime is None:
            return self.make_result("WARN", "No files found in backup folder")

        age_days = max(0.0, (time.time() - newest_mtime) / 86400)

        if age_days > self.max_age_days:
            status = "WARN"
            detail = f"No files newer than {self.max_age_days} days (newest: {age_days:.1f} days old)"
        else:
            status = "OK"
            detail = f"Newest file is {age_days:.1f} days old (limit: {self.max_age_days} days)"

        return self.make_result(status, detail)


class WebsiteCheck(Check):
    """Check if a website responds with 2xx, measures speed, and optionally checks page content."""

    def __init__(self, url, timeout=5, max_response_ms=1500, expected_word=None):
        super().__init__(f"Website ({url})")
        self.url = url
        self.timeout = timeout
        self.max_response_ms = max_response_ms
        self.expected_word = expected_word
        self.last_status_code = "ERR"
        self.last_response_ms = 0.0

    def run(self):
        try:
            response = requests.get(self.url, timeout=self.timeout)
            response_ms = round(response.elapsed.total_seconds() * 1000, 1)
            status_code = response.status_code

            self.last_status_code = status_code
            self.last_response_ms = response_ms

            if 200 <= status_code < 300:
                if self.expected_word and self.expected_word.lower() not in response.text.lower():
                    return self.make_result(
                        "FAIL",
                        f"HTTP {status_code} | Missing expected word '{self.expected_word}'",
                    )

                if response_ms > self.max_response_ms:
                    return self.make_result(
                        "WARN",
                        f"HTTP {status_code} | Slow response: {response_ms} ms (limit: {self.max_response_ms} ms)",
                    )
                return self.make_result("OK", f"HTTP {status_code} | {response_ms} ms")

            return self.make_result("FAIL", f"HTTP {status_code} | {response_ms} ms")

        except requests.exceptions.Timeout:
            self.last_status_code = "TIMEOUT"
            self.last_response_ms = 0.0
            return self.make_result("FAIL", f"Request timed out after {self.timeout}s")

        except requests.exceptions.ConnectionError:
            self.last_status_code = "CONN_ERR"
            self.last_response_ms = 0.0
            return self.make_result("FAIL", "Connection failed (DNS error or unreachable)")

        except requests.exceptions.RequestException as e:
            self.last_status_code = "ERR"
            self.last_response_ms = 0.0
            return self.make_result("FAIL", f"Request error: {e}")


if __name__ == "__main__":
    checks = [
        DiskSpaceCheck(".", min_free_percent=20),
        FolderSizeCheck(".", max_folder_mb=500),
        LargeFileCheck(".", max_file_mb=100),
    ]
    for check in checks:
        print(check.run())