#!/Users/kilgo/AppData/Local/Programs/Python/Python38/python.exe
"""Local Apache trial. Store a bounded JSON submission outside the web root."""

import json
import os
from pathlib import Path
import re
import sys
import tempfile
from datetime import datetime, timezone


INBOX = Path(__file__).resolve().parents[1] / "sumo89-contact-trial"
LIMIT = 65536
FIELDS = {"name", "email", "subject", "url", "message", "origin_title", "origin_url"}


def receive():
    if os.environ.get("REQUEST_METHOD") != "POST":
        return "405 Method Not Allowed", {}
    if os.environ.get("CONTENT_TYPE", "").split(";")[0] != "application/json":
        return "415 Unsupported Media Type", {}
    try:
        size = int(os.environ.get("CONTENT_LENGTH", "0"))
        if not 0 < size <= LIMIT:
            return "413 Payload Too Large", {}
        data = json.loads(sys.stdin.buffer.read(size).decode("utf-8"))
        if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
            return "400 Bad Request", {}
        ref = data.pop("reference", "")
        if not re.fullmatch("[0-9a-f]{32}", ref) or not data.get("message", "").strip() or data.keys() - FIELDS:
            return "400 Bad Request", {}
    except (ValueError, RecursionError):
        return "400 Bad Request", {}

    # Publish only complete records. Repeating a timed-out request is safe.
    target = INBOX / (ref + ".json")
    record = dict(data, reference=ref, received_utc=datetime.now(timezone.utc).isoformat())
    with tempfile.NamedTemporaryFile(dir=INBOX, delete=False) as file:
        temp = Path(file.name)
    try:
        temp.write_text(json.dumps(record), encoding="utf-8")
        try:
            os.link(temp, target)
        except FileExistsError:
            saved = json.loads(target.read_text(encoding="utf-8"))
            saved.pop("received_utc")
            if saved != dict(data, reference=ref):
                return "409 Conflict", {}
    finally:
        temp.unlink()
    return "200 OK", {"reference": ref}


if __name__ == "__main__":
    if sys.platform == "win32":
        import msvcrt
        msvcrt.setmode(sys.stdin.fileno(), os.O_BINARY)
    try:
        status, result = receive()
    except OSError:
        status, result = "503 Service Unavailable", {}
    print("Status:", status)
    print("Content-Type: application/json")
    print("Cache-Control: no-store")
    print()
    print(json.dumps(result))
