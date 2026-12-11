"""Project audited KiCad records into the manual v1 runtime contract."""
import hashlib
import json
from pathlib import Path
from shutil import copytree

ROOT = Path(__file__).resolve().parents[2]
BUNDLES = ROOT / ".circuit-cache/bundles"
SKILLS = ROOT / ".claude/skills"
AUDIT = "component-spec-audit"
INTEGRATION = "circuit-spec-integration"


FUNCTIONS = {
    "c14663": "Header bypass capacitor",
    "c15850": "Rail bulk capacitor",
    "c16072": "Positive twelve volt polarity protection",
    "c17520": "Indicator resistor",
    "c19171392": "Indicator LED",
    "c2286": "Indicator LED",
    "c25623": "Indicator resistor",
    "c25804": "Gate resistor",
    "c260889": "Gate clamp",
    "c305825": "FASTON input",
    "c347462": "Five volt polarity protection",
    "c353317": "Twelve volt transient suppressor",
    "c4749189": "Shrouded Eurorack IDC output",
    "c5382145": "Indicator LED",
    "c8465": "Screw terminal input",
    "c87410": "Negative twelve volt polarity protection",
    "c908214": "Five volt transient suppressor",
}


def write(path, **data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"schema_version": 1, **data}, ensure_ascii=False, indent=2) + "\n")


def bundle(record):
    code = record["lcsc"].lower()
    rid, sid, owner = "rec-" + code, "src-" + code, "component-" + code
    directory = BUNDLES / owner
    source = record["source"]
    digest = hashlib.sha256((ROOT / source["local_path"]).read_bytes()).hexdigest()
    if digest != source["sha256"]:
        raise ValueError(f"{code} source hash mismatch")
    placements = record["placements"]
    identity = {key: record[key] for key in ("mpn", "manufacturer", "lcsc")}
    identity.update(line_id="line-" + code, package=placements[0]["footprint"].split(":")[-1])
    pages = record["reviewed_page_locators"]
    locator = "Specification sections on PDF pages " + ", ".join(map(str, pages))
    write(directory / "sources.json", sources=[dict(
        source_id=sid, record_id=rid, document_title=f"{record['manufacturer']} {record['mpn']}",
        document_number=record["mpn"], revision="Not recorded", document_date="Not recorded",
        authoritative_url=source["url"], alternate_authoritative_url="", retrieval_date=source["retrieved_on"],
        authority_class="MANUFACTURER_MIRROR", sha256=digest, availability="AVAILABLE",
        physical_pdf_page_index=pages[0] - 1, printed_page_label="PDF " + ", ".join(map(str, pages)),
        locator=locator, evidence_extract="Reviewed supplier copy for " + code + ". " + " ".join(record["facts"])
    )])
    facts = []
    for group, values in [("manufacturer", [record["manufacturer"]]), ("review", record["facts"]),
                          ("decision", record["design_decisions"]), ("check", record["open_checks"])]:
        for i, value in enumerate(values, 1):
            key = group if group == "manufacturer" else f"{group}-{i}"
            project = group in ("decision", "check")
            facts.append({
                "record_id": rid, "source_id": sid, "fact_id": f"fact-{code}-{key}",
                "class": "PROJECT_STATE", "value": value, "unit": "NONE",
                "conditions": "Board integration pending acceptance" if project else "Supplier mirror. Independent primary confirmation pending.",
                "locator": locator, "provenance": "PROJECT-CHOICE" if project else "UNVERIFIED",
                "verdict": "NEEDS BENCH" if project else "UNSOURCED", "depends_on": [], "expression": ""
            })
    ids = [f["fact_id"] for f in facts]
    write(directory / "facts.json", facts=facts)
    domain = "Identity, electrical limits and assembled performance"
    write(directory / "coverage.json", coverage=[dict(
        coverage_id="cov-" + code, record_id=rid, domain=domain, status="OPEN",
        reason="Supplier-hosted evidence requires primary confirmation. " + " ".join(record["open_checks"]),
        fact_ids=ids, blocking_fact_ids=ids)])
    write(directory / "manifest.json", skill=owner, records=[dict(
        **identity, record_id=rid, kind="standalone", parent_record_id=None,
        source_ids=[sid], fact_ids=ids, interaction_ids=[], open_domains=[domain])])
    write(directory / "interactions.json", interactions=[])
    function = FUNCTIONS[code]
    write(directory / "routing.json", routes=[dict(
        route_id="route-" + code, record_id=rid,
        aliases=dict(mpn=[record["mpn"]], manufacturer=[record["manufacturer"]], lcsc=[record["lcsc"]], function=[function]),
        positive=[record["lcsc"], record["mpn"]], negative=[code + "X"])])
    write(directory / "pin-map.json", pin_maps=[dict(
        pin_map_id=f"pin-{code}-{p['reference'].lower()}", record_id=rid, symbol=p["symbol"],
        footprint=p["footprint"], reviewed_by="KiCad project audit, " + p["reference"],
        pins=[dict(symbol_pin=k, footprint_pad=k, name=p["reference"] + "." + k, function=net or "Unconnected")
              for k, net in p["pins"].items()]) for p in placements])
    (directory / "SKILL.md").write_text(
        f"---\nname: {owner}\ndescription: Use this exact component record for the fitted part {code} when checking zudo-bus electrical or assembly requirements.\n---\n\n" + record["role"] + "\n")
    return dict(**identity, owner_skill=owner, dnp=False, identity_state="UNRESOLVED",
                source_state="AVAILABLE", function=function,
                placements=[dict(board="zudo-bus", refdes=p["reference"]) for p in placements])


def main():
    for name in (AUDIT, INTEGRATION):
        copytree(ROOT / "circuit" / name, BUNDLES / name, dirs_exist_ok=True)
    records = [json.loads(p.read_text()) for p in sorted(SKILLS.glob("component-c*/record.json"))]
    lines = [bundle(record) for record in records]
    selected = json.loads((ROOT / "circuit/publication/selection.json").read_text())["recordIds"]
    pads = {
        "pin-" + r["lcsc"].lower() + "-" + p["reference"].lower(): {
            "ref": p["reference"],
            "points": [[pad["pin"], *pad["xy_mm"]] for pad in p["pads"]]
        } for r in records if "rec-" + r["lcsc"].lower() in selected for p in r["placements"]
    }
    (ROOT / ".circuit-cache/pads.json").write_text(json.dumps(pads) + "\n")
    features = json.loads((SKILLS / "component-board-features/record.json").read_text())["placements"]
    audit = BUNDLES / AUDIT / "references"
    write(audit / "inventory.json", generator_specs=[], lines=lines,
          assertions=dict(orderable_lines=17, fitted_lines=17, dnp_or_hand_fit_lines=0, fitted_placements=49, dnp_placements=0),
          exclusions=[dict(board="zudo-bus", refdes=p["reference"], reason=p["value"]) for p in features])
    write(audit / "direct-routing.json", cases=[dict(line_id=line["line_id"], negative=line["lcsc"] + "X") for line in lines])


if __name__ == "__main__":
    main()
