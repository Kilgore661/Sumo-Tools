import json

from src.messages.viewer import render, render_url
from src.products.make_site89.url_rules import HOSTS, PATHS


def test_site_links():
    rules = {"hosts": HOSTS, "paths": PATHS, "pages": {
        "career_comparisons": {"defaults": {}, "choices": {"skill": ["rating"]}},
        "contact": {"defaults": {}, "choices": {}},
    }}
    for host in ("192.168.0.146", "68.66.241.105", "www.661.org.uk", "661.org.uk"):
        for path in ("sumo-tools89/", "sumo-tools89/index.html", "sumo_tools89/index.html"):
            url = f"http://{host}/{path}?page=career_comparisons&skill=rating#top"
            assert render_url(url, rules).startswith(f'<a href="{url.replace("&", "&amp;")}"')
    for host, page in (("example.org", "contact"), ("661.org.uk@evil.test", "contact"),
                       ("661.org.uk", "unknown"), ("661.org.uk", "contact&page=bad")):
        html = render_url(f"http://{host}/sumo-tools89/index.html?page={page}", rules)
        assert 'class="invalid-url"' in html and "href=" not in html
    assert render_url("https://example.org/", rules) == "https://example.org/"


def test_private_snapshot(tmp_path):
    assert "No messages to display" in render(tmp_path)
    for hour in (10, 11):
        data = dict(received_utc=f"2026-12-14T{hour}:00:00+00:00",
                    message=f"{hour} 相撲\n<script>alert(1)</script>",
                    url="https://example.org/?a&b", origin_title="Ratings")
        (tmp_path / f"{hour}.json").write_text(json.dumps(data))
    (tmp_path / "bad.json").write_text("{")
    html = render(tmp_path)
    assert html.index("11 相撲") < html.index("10 相撲")
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert "Anonymous" in html and "(No subject)" in html
    assert "a&amp;b" in html and "Ratings" in html
    assert "Could not read bad.json" in html
