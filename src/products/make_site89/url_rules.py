"""Compile public URL choices from the same panels and data as the site."""

import csv
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit


RULES_PATH = "runtime/url-rules.json"
HOSTS = {"192.168.0.146", "68.66.241.105", "www.661.org.uk", "661.org.uk"}
PATHS = {f"/{folder}/{entry}" for folder in ("sumo-tools89", "sumo_tools89")
         for entry in ("", "index.html")}
MONTHS = {"01", "03", "05", "07", "09", "11"}


def compile_rules(manifest, root: Path):
    def load(relative):
        return json.loads((root / relative).read_text(encoding="utf-8"))

    pages = {}
    for panel in manifest["ui"]["content_panels"]:
        page = panel["page_id"]
        content = panel["contents"]
        artifact = manifest["artifacts"][content["pa_panel"]["pa"]["artifact_id"]]
        filters = (content["filter_section"] or {}).get("filters", [])
        defaults, choices = {}, {}
        rule = pages[page] = {"defaults": defaults, "choices": choices}
        for field in filters:
            key = field["url_key"] or field["id"]
            default = field["default"]
            defaults[key] = str(default).lower() if isinstance(default, bool) else str(default)
            if field["control"] == "checkbox":
                choices[key] = ["true", "false"]
            elif field["values"]:
                choices[key] = [str(item["value"]) for item in field["values"]]

        sources = {item["id"]: item["path"] for item in artifact.get("data_sources", [])}
        if "rikishi" in panel["public_url_keys"]:
            rule["rikishi"] = sorted(load(sources["trajectory_master"]).get("points_by_rikishi", {}))
        if page == "prospects":
            choices["x"] = ["age", "date"]
        if {"year", "month"} <= defaults.keys():
            index = load(artifact["indexed_source"]["index_path"])
            rule["latest"] = index.get("default_basho", "").replace("/", "")
            rule["calendar"] = {
                row["basho"].replace("/", ""): [str(day["day"]) for day in row.get("days", [])
                                                if not day.get("disabled")]
                for row in index["entries"] if row.get("basho")
            }
        if page == "fastest_risers":
            rule["routes"] = sorted(load(artifact["rows_source"]["path"])["routes"])
        if page == "finish_by_chii":
            ranks = {}
            for direction in choices["direction"]:
                with (root / sources[direction + "_thresholds"]).open(encoding="utf-8-sig", newline="") as stream:
                    for row in csv.DictReader(stream):
                        key = direction + ":" + row["division"].lower()
                        ranks.setdefault(key, set()).add(row["chii"])
            rule["ranks"] = {key: sorted(values) for key, values in ranks.items()}
    return {"hosts": sorted(HOSTS), "paths": sorted(PATHS), "pages": pages}


def valid_calendar(params, rule):
    aliases = {"basho", "basho_date"} & params.keys()
    if len(aliases) > 1 or ("year" in params) != ("month" in params):
        return False
    if aliases and "year" in params:
        return False
    date = params.get("basho", params.get("basho_date", "latest"))
    if "year" in params:
        year, month = params["year"], params["month"]
        if (year, month) != ("latest", "latest"):
            date = year + month.zfill(2)
            if len(year) != 4 or not month:
                return False
    if date == "latest":
        date = rule["latest"]
    calendar = rule["calendar"]
    if date:
        if not re.fullmatch("[0-9]{6}", date) or date[4:] not in MONTHS:
            return False
        # The browser also offers empty tournament slots within these years.
        if not calendar or not min(calendar)[:4] <= date[:4] <= max(calendar)[:4]:
            return False
    elif aliases:
        return False
    return not params.get("day") or params["day"] in calendar.get(date, [])


def valid_query(query, rules):
    pairs = parse_qsl(query, keep_blank_values=True)
    params = dict(pairs)
    if len(params) != len(pairs):
        return False
    page = params.pop("page", "")
    if page == "elo89_technical_account":
        page = "elo89_explanation"
    rule = rules["pages"].get(page)
    if rule is None:
        return False
    choices = rule["choices"]
    allowed = set(choices)
    if "calendar" in rule:
        allowed.update(("year", "month", "basho", "basho_date"))
        if "day" in rule["defaults"]:
            allowed.add("day")
        if not valid_calendar(params, rule):
            return False
    if "rikishi" in rule:
        allowed.add("rikishi")
        if "rikishi" in params and not set(params["rikishi"].split(",")) <= set(rule["rikishi"]):
            return False
    state = {**rule["defaults"], **params}
    if "routes" in rule and f"{state['start']}:{state['finish']}" not in rule["routes"]:
        return False
    if "ranks" in rule:
        allowed.add("chii")
        key = f"{state['direction']}:{state['division']}"
        if "chii" in params and params["chii"] not in rule["ranks"].get(key, []):
            return False
    return params.keys() <= allowed and all(
        params[key] in choices[key] for key in choices.keys() & params.keys()
    )


def site_link(value, rules):
    """Return True, False or None for recognised, invalid or unrelated links."""
    try:
        url = urlsplit(value)
    except ValueError:
        return None
    if url.scheme not in {"http", "https"} or url.path not in rules["paths"]:
        return None
    return (url.netloc.lower() in rules["hosts"]
            and not any(c.isspace() or ord(c) < 32 for c in value)
            and valid_query(url.query, rules))


class PageLinks(HTMLParser):
    def __init__(self, rules, path):
        super().__init__()
        self.rules = rules
        self.path = path

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag != "a" or not href:
            return
        url = urlsplit(href)
        valid = site_link(href, self.rules)
        if not url.netloc and url.path in ("", "index.html", "./index.html") and url.query:
            valid = valid_query(url.query, self.rules)
        if valid is False:
            raise ValueError(f"{self.path}:{self.getpos()[0]}: invalid site URL {href!r}")


def publish_url_rules(manifest, root):
    """Check generated navigation and prose before allowing deployment.

    The viewer uses the same rules offline. This checks page queries,
    not anchor targets, external availability or links created by JavaScript.
    """
    rules = compile_rules(manifest, root)
    for path in [root / "index.html", *sorted((root / "prose").rglob("*.html"))]:
        parser = PageLinks(rules, path.relative_to(root))
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
    (root / RULES_PATH).write_text(json.dumps(rules, indent=2), encoding="utf-8")
