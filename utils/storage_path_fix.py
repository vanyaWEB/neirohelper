import os
import json


def ensure_user_file(path="storage/users.json"):
    os.makedirs("storage", exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=4)
