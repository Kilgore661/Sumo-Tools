import json
import os
from pathlib import Path
import subprocess
import sys


def test_contact_trial(tmp_path):
    script = tmp_path / "cgi-bin" / "sumo89-contact.py"
    script.parent.mkdir()
    source = Path(__file__).resolve().parents[1] / "src/messages/cgi" / script.name
    script.write_bytes(source.read_bytes())
    inbox = tmp_path / "sumo89-contact-trial"

    def post(**fields):
        payload = json.dumps(fields, ensure_ascii=False).encode()
        env = dict(os.environ, REQUEST_METHOD="POST", CONTENT_TYPE="application/json",
                   CONTENT_LENGTH=str(len(payload)))
        return subprocess.check_output([sys.executable, str(script)], input=payload, env=env)

    ref = "a" * 32
    data = dict(reference=ref, message="相撲\nTrial")
    assert b"503 Service Unavailable" in post(**data)
    inbox.mkdir()
    assert b"400 Bad Request" in post(reference=ref, message=" ")
    assert b"400 Bad Request" in post(reference="../other", message="x")
    assert b"413 Payload Too Large" in post(reference=ref, message="x" * 65537)
    receipt = post(**data)
    assert json.loads(receipt.splitlines()[-1]) == {"reference": ref}
    assert post(**data) == receipt
    assert b"409 Conflict" in post(reference=ref, message="different")
    saved, = inbox.iterdir()
    assert json.loads(saved.read_text())["message"] == data["message"]
