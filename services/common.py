import json
from datetime import datetime, timezone
from uuid import uuid4

from storage import read_collection, write_collection


def parse_request(request):
    try:
        data = json.loads(request)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("Request must be a valid JSON string.") from exc
    if not isinstance(data, dict):
        raise ValueError("Request must contain a JSON object.")
    return data


def dump_response(data):
    return json.dumps(data, ensure_ascii=False)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_id():
    return str(uuid4())


def required(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{key}' is required.")
    return value.strip()


def bounded_text(data, key, maximum, required_field=True):
    value = data.get(key)
    if value is None and not required_field:
        return ""
    if not isinstance(value, str) or (required_field and not value.strip()):
        raise ValueError(f"'{key}' is required and must be text.")
    value = value.strip()
    if len(value) > maximum:
        raise ValueError(f"'{key}' must be at most {maximum} characters.")
    return value


def collection(name):
    return read_collection(name)


def save(name, records):
    write_collection(name, records)


def get_record(records, record_id, label):
    record = records.get(record_id)
    if record is None:
        raise ValueError(f"{label} not found.")
    return record
