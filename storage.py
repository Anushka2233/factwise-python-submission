"""Small JSON-file persistence layer used by the planner services."""
import json
import os
import threading
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "db"
_LOCK = threading.RLock()


def read_collection(name):
    path = DB_DIR / f"{name}.json"
    with _LOCK:
        if not path.exists():
            return {}
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)


def write_collection(name, data):
    DB_DIR.mkdir(parents=True, exist_ok=True)
    path = DB_DIR / f"{name}.json"
    temp_path = path.with_suffix(".tmp")
    with _LOCK:
        with temp_path.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
        os.replace(temp_path, path)
