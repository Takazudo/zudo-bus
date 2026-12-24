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
        **{f"J{i}": "C4749189" for i in range(101, 113)},
        **{ref: "C8465" for ref in ("P1", "P2", "P7", "P8")},
    }
    if len(review) != 16 or {r["Designator"]: r["LCSC Part"] for r in review} != manual:
        raise ValueError("THT review disagrees with the proposed second operation")
    parts = {}
    for line in bom:
        for ref in line["Designator"].split(","):
            if ref in parts:
                raise ValueError(f"Duplicate BOM designator {ref}")
            parts[ref] = line["JLCPCB Part #"]
    if len(parts) != 59 or sorted(parts) != sorted(r["Designator"] for r in cpl):
        raise ValueError("Expected 59 unique matching placements")
    if {ref: parts[ref] for ref in manual} != manual:
        raise ValueError("Connector part mismatch")
    service = {ref for ref, code in parts.items() if code not in manual.values()}
    if service != parts.keys() - manual.keys() or len(bom) != 16:
        raise ValueError("Cannot separate connector lines by purchasing code")
    if len([r for r in bom if r["JLCPCB Part #"] not in manual.values()]) != 14:
        raise ValueError("Expected 14 service lines")
    print("Alternate split verified: 43 SMD / 14 lines + 16 THT / 2 lines")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
