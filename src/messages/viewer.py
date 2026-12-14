"""Generate a private, offline snapshot of the local Apache inbox."""

import argparse
import json
import os
import sys
import webbrowser
from datetime import datetime, timezone
from html import escape
from pathlib import Path

if __package__ in (None, ""):  # Direct invocation by the Windows launcher.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.products.make_site89.url_rules import RULES_PATH, site_link


INBOX = Path(r"A:\local\sumo89-contact-trial")
TOKENS = Path(__file__).resolve().parents[1] / "products/make_site89/runtime/css/01-tokens.css"
RULES_FILE = Path(__file__).resolve().parents[2] / "files/output/make_site89" / RULES_PATH


def render_url(value, rules):
    text = escape(value)
    valid = site_link(value, rules) if rules else None
    if valid is None:
        return text
    if not valid:
        return f'<span class="invalid-url">{text}</span>'
    return f'<a href="{text}" target="_blank" rel="noopener noreferrer">{text}</a>'


def read_message(path, rules):
    record = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record, dict) or not all(isinstance(v, str) for v in record.values()):
        raise ValueError("Invalid record")
    received = datetime.fromisoformat(record["received_utc"]).astimezone(timezone.utc)
    subject = escape(record.get("subject", "").strip() or "(No subject)")
    sender = escape(record.get("name", "").strip() or "Anonymous")
    body = escape(record["message"])
    details = []
    for key, label in (("email", "Email"), ("url", "Relevant page"),
                       ("origin_title", "Opened Contact from"), ("origin_url", "Origin URL"),
                       ("reference", "Reference")):
        if record.get(key):
            value = render_url(record[key], rules) if key in {"url", "origin_url"} else escape(record[key])
            details.append(f"<dt>{label}</dt><dd>{value}</dd>")
    return received, f"""
    <article>
      <header><h2>{subject}</h2><time>{received:%d %b %Y · %H:%M:%S} UTC</time></header>
      <strong>{sender}</strong>
      <p>{body}</p>
      <dl>{''.join(details)}</dl>
    </article>"""


def render(inbox):
    messages, errors = [], []
    try:
        rules = json.loads(RULES_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        rules = None
        errors.append("<p>Site URL rules unavailable. Rebuild make_site89 to enable links.</p>")
    for path in sorted(inbox.iterdir()):
        if path.suffix != ".json":
            continue
        try:
            messages.append(read_message(path, rules))
        except (KeyError, ValueError, OSError, RecursionError):
            errors.append(f"<p>Could not read {escape(path.name)}</p>")
    messages.sort(key=lambda item: item[0], reverse=True)
    count = len(messages)
    rows = "".join(html for _, html in messages)
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Messages | Sumo ’89</title>
<style>
{TOKENS.read_text(encoding="utf-8")}
body {{margin:0;background:var(--page-bg);color:var(--page-fg);font:16px/1.5 Arial,Helvetica,sans-serif}}
main {{max-width:900px;margin:auto;padding:1.5rem 1rem;overflow-wrap:anywhere}}
header {{display:flex;align-items:baseline;justify-content:space-between;gap:.3rem 1rem;flex-wrap:wrap}}
h1,h2 {{margin:0;font-size:20px}}
h2 {{font-size:18px}}
small,time,dt {{color:#bdd0eb;font-size:14px}}
article {{background:var(--artifact-row-odd-bg);padding:1rem 1.25rem}}
article:nth-of-type(even) {{background:var(--artifact-row-even-bg)}}
article:first-of-type {{margin-top:1rem;border-top:1px solid #92a7bb}}
strong {{font-weight:normal;color:#c9def8}}
article p {{white-space:pre-wrap}}
dl {{display:grid;grid-template-columns:auto minmax(0,1fr);gap:.25rem 1rem;margin:0;font-size:14px}}
dd {{margin:0}}
a {{color:#addcff}}
.invalid-url {{color:#ff9696}}
@media(max-width:560px) {{dl {{display:block}} dt {{margin-top:.5rem}}}}
</style>
<main>
<header><h1>Sumo ’89 · Messages</h1><small>Local inbox · {count} message{'s' if count != 1 else ''}</small></header>
<small>Snapshot taken {datetime.now(timezone.utc):%d %b %Y at %H:%M:%S} UTC · Newest first</small>
{''.join(errors)}
{rows or '<p>No messages to display.</p>'}
</main></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-open", action="store_true")
    args = parser.parse_args()
    report = Path(os.environ["LOCALAPPDATA"]) / "Sumo-Tools/messages.html"
    html = render(INBOX)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(html, encoding="utf-8", errors="replace")
    print(report)
    if not args.no_open:
        webbrowser.open(report.as_uri())
