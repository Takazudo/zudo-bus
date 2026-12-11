"""Cross-check an SMD-only service split without modifying the order package."""

import csv
import sys
from pathlib import Path


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def check(package):
    pcb = package / "pcb"
    bom = rows(pcb / "bom.csv")
    cpl = rows(pcb / "cpl.csv")
    review = rows(pcb / "through-hole-review.csv")
    manual = {
        **{f"J{i}": "C4749189" for i in range(101, 109)},
        **{f"P{i}": "C8465" for i in range(1, 3)},
        **{f"P{i}": "C305825" for i in range(3, 7)},
    }
    if len(review) != 14 or {r["Designator"]: r["LCSC Part"] for r in review} != manual:
        raise ValueError("THT review disagrees with the proposed second operation")
    parts = {}
    for line in bom:
        for ref in line["Designator"].split(","):
            if ref in parts:
                raise ValueError(f"Duplicate BOM designator {ref}")
            parts[ref] = line["JLCPCB Part #"]
    if len(parts) != 49 or sorted(parts) != sorted(r["Designator"] for r in cpl):
        raise ValueError("Expected 49 unique matching placements")
    if {ref: parts[ref] for ref in manual} != manual:
        raise ValueError("Connector part mismatch")
    service = {ref for ref, code in parts.items() if code not in manual.values()}
    if service != parts.keys() - manual.keys() or len(bom) != 17:
        raise ValueError("Cannot separate connector lines by purchasing code")
    if len([r for r in bom if r["JLCPCB Part #"] not in manual.values()]) != 14:
        raise ValueError("Expected 14 service lines")
    print("Alternate split verified: 35 SMD / 14 lines + 14 THT / 3 lines")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
