"""Check the standalone static artifact against the actual HTML and the audited placements."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

DIST = Path("doc/dist")
PUBLIC = Path("doc/public")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.refs = []
        self.ids = []
        self.feed(path.read_text())
        self.close()

    def require_fragments(self, *fragments):
        for fragment in fragments:
            if self.ids.count(fragment) != 1:
                raise ValueError(f"{self.path}: expected exactly one #{fragment}")

    def part_link(self, url):
        """The part that a link into the 3D viewer selects."""
        state, = parse_qs(url.query, strict_parsing=True)["stage-assembly"]
        entries = dict(entry.split(":") for entry in state.split(";"))
        camera = [float(value) for value in entries["camera"].split(",")]
        if url.fragment != "assembly" or set(entries) != {"selected", "camera"} or len(camera) != 6:
            raise ValueError(f"{self.path}: unexpected viewer link {url.geturl()}")
        return entries["selected"]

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
            if not is_built(url.path):
                raise ValueError(f"{self.path}: missing {value}")
            if url.path == "/docs/assembly/" and url.query:
                self.refs.append(self.part_link(url))


def is_built(path):
    target = DIST / unquote(path.lstrip("/"))
    return target.is_file() or (target / "index.html").is_file()


def check_redirects():
    rules = [line.split() for line in (PUBLIC / "_redirects").read_text().splitlines() if line.strip()]
    for source, target, _ in rules:
        if target.startswith("/") and not is_built(urlsplit(target).path):
            raise ValueError(f"_redirects: {source} points at missing {target}")
        if is_built(source.removesuffix("/*")):
            raise ValueError(f"_redirects: {source} is still a built page")


def main():
    check_redirects()
    for path in PUBLIC.rglob("*"):
        if path.is_file() and (DIST / path.relative_to(PUBLIC)).read_bytes() != path.read_bytes():
            raise ValueError(f"Changed public bytes: {path}")
    placements = json.loads(Path("components/placements.json").read_text())
    found = []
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
            expected = sorted(item["reference"] for item in placements[code])
            if sorted(page.refs) != expected:
                raise ValueError(f"{path}: expected viewer references {expected}, got {page.refs}")
            found += expected
    if len(found) != 59:
        raise ValueError(f"Expected all 59 fitted placements, found {len(found)}")
    if set(json.loads((DIST / "models/zudo-bus.stage.json").read_text())["parts"]) != set(found):
        raise ValueError("The 3D model and the component records name different parts")
    print("All fitted viewer links, site paths and public file bytes verified.")


if __name__ == "__main__":
    main()
