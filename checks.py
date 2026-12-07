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


if __name__ == "__main__":
    sample = Check("Test check")
    print("Check name:", sample.name)
    print("Sample result dict:", sample.make_result("OK", "Everything is working"))