import json
import os


def load_config(path="config.json"):
    """Load monitoring settings from a JSON config file."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    config = load_config()
    print("Loaded config:", config)