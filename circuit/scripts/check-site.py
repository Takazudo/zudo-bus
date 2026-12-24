"""Check the standalone static artifact against the actual HTML and the audited placements."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

DIST = Path("doc/dist")
PUBLIC = Path("doc/public")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.refs = set()
        self.ids = []
        self.feed(path.read_text())
        self.close()

    def require_fragments(self, *fragments):
        for fragment in fragments:
            if self.ids.count(fragment) != 1:
                raise ValueError(f"{self.path}: expected exactly one #{fragment}")

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.append(attributes["id"])
        for field in ("src", "href", "poster", "data-model-url"):
            value = attributes.get(field)
            if not value or not value.startswith("/") or value.startswith("//"):
                continue
            url = urlsplit(value)
            if url.path == "/pj/zudo-bus" or url.path.startswith("/pj/zudo-bus/"):
                raise ValueError(f"{self.path}: obsolete shop base: {value}")
            target = DIST / unquote(url.path.lstrip("/"))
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
        if path.parent == DIST / "docs/components/integration":
            rules = json.loads(Path("circuit/circuit-spec-integration/references/rules.json").read_text())
            page.require_fragments("bench-acceptance-sequence", "reusable-records",
                                   *(rule["rule_id"] for rule in rules["rules"]))
        if code in placements:
            page.require_fragments("verified-component-facts", "decisions-for-this-board",
                                   "open-checks--hardware-untested", "fitted-pin-map")
            expected = {item["reference"] for item in placements[code]}
            if page.refs != expected:
                raise ValueError(f"{path}: expected viewer references {expected}, got {page.refs}")
            found += len(expected)
    if found != 59:
        raise ValueError(f"Expected all 59 fitted placements, found {found}")
    print("All fitted viewer links, site paths and public file bytes verified.")


if __name__ == "__main__":
    main()
