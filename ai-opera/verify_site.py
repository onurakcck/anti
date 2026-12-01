"""Independent checks for the FloristMan local prototype."""

from html.parser import HTMLParser
import json
from pathlib import Path
import re
from collections import Counter
from urllib.parse import urlparse, parse_qs


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.id_counts = Counter()
        self.links = []
        self.images = []
        self.scripts = []
        self.references = []
        self.headings = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
            self.id_counts[a["id"]] += 1
        for attr in ("aria-controls", "aria-labelledby"):
            if attr in a:
                self.references.extend(a[attr].split())
        if tag in {"h1", "h2", "h3"}:
            self.headings.append(tag)
        if tag == "a":
            self.links.append(a.get("href", ""))
        if tag == "img":
            self.images.append(a)
        if tag == "script" and "src" in a:
            self.scripts.append(a["src"])


root = Path(__file__).parent / "site"
html = (root / "index.html").read_text(encoding="utf-8")
css = (root / "styles.css").read_text(encoding="utf-8")
js = (root / "script.js").read_text(encoding="utf-8")
tags = Tags()
tags.feed(html)

assert "\ufffd" not in html + css + js
assert max(tags.id_counts.values(), default=0) == 1
assert all(ref in tags.ids for ref in tags.references)
assert tags.headings.count("h1") == 1
assert all(href[1:] in tags.ids for href in tags.links if href.startswith("#"))
assert all((root / src).is_file() for src in tags.scripts)
assert (root / "styles.css").is_file()
assert any(href == "tel:+905325831014" for href in tags.links)
assert any("floristmancicekcilik" in href for href in tags.links)
assert any(urlparse(href).hostname == "www.google.com" for href in tags.links)
whatsapp = [urlparse(href) for href in tags.links if urlparse(href).hostname == "wa.me"]
assert len(whatsapp) >= 4
assert all(u.path == "/905325831014" and parse_qs(u.query).get("text") for u in whatsapp)
assert all(image.get("alt") for image in tags.images)
assert all(urlparse(image["src"]).scheme == "https" for image in tags.images)
structured = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
assert structured
business = json.loads(structured.group(1))
assert business["telephone"] == "+905325831014"
assert business["address"]["postalCode"] == "06490"
assert "prefers-reduced-motion" in css and "Escape" in js
print(f"OK: {len(tags.links)} links, {len(whatsapp)} WhatsApp CTAs, {len(tags.images)} illustrative photos")
