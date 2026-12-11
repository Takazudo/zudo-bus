"""Check Netlify's flat artifact against the actual HTML and the audited placements."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

BASE = "/pj/zudo-bus/"
DIST = Path("doc/dist")
PUBLIC = Path("doc/public")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.refs = set()
        self.feed(path.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        for field in ("src", "href", "poster", "data-model-url"):
            value = attributes.get(field)
            if not value or not value.startswith("/") or value.startswith("//"):
                continue
            url = urlsplit(value)
            if not url.path.startswith(BASE):
                raise ValueError(f"{self.path}: outside deployment base: {value}")
            target = DIST / unquote(url.path[len(BASE):])
            if not target.is_file() and not (target / "index.html").is_file():
                raise ValueError(f"{self.path}: missing {value}")
            if url.path.endswith("/bus-preview/bus-3d.html") and url.query.startswith("ref="):
                self.refs.add(url.query[4:])


def main():
    for path in PUBLIC.rglob("*"):
        if path.is_file() and (DIST / path.relative_to(PUBLIC)).read_bytes() != path.read_bytes():
            raise ValueError(f"Changed public bytes: {path}")
    placements = json.loads(Path("components/placements.json").read_text())
    found = 0
    for path in DIST.rglob("index.html"):
        page = Page(path)
        code = path.parent.name.upper()
        if code in placements:
            expected = {item["reference"] for item in placements[code]}
            if page.refs != expected:
                raise ValueError(f"{path}: expected viewer references {expected}, got {page.refs}")
            found += len(expected)
    if found != 49:
        raise ValueError(f"Expected all 49 fitted placements, found {found}")
    print("All fitted viewer links, site paths and public file bytes verified.")


if __name__ == "__main__":
    main()
