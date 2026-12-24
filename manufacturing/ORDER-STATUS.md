# r5 checkout on hold

The r5 package (2026-12-24) replaces r4 for any new review: twelve headers, 220 × 42 mm, the same screw terminals at both ends and no FASTON tabs. It is prepared and verified as files only. Read [the supplier review](r5-review.md) and [order notes](ORDER-NOTES.md). Physical evidence is tracked separately in [issue 11](https://github.com/Takazudo/zudo-bus/issues/11).

## r4 (2026-12-11): prepared and verified, not ordered

The eight-header r4 stack specifies 70 µm on both faces. Its [supplier review](r4-review.md) stays valid for the unchanged protection parts.

## r3 (2026-12-11): prepared and verified, not ordered

The `2026-12-11-r3` package carries the protected MOSFET power path for the regulated zudo-pd outputs. It passed the repository's export, independent verification and tamper tests. Its job file encoded 35 µm copper despite the 2 oz order notes. No r3 order has been placed; ordering is the owner's decision. Vendor stock, DFM and placement preview, and all physical tests are pending.

## r2 (2026-09-20): order placed

On 2026-09-20, the user confirmed that the JLCPCB order was placed. The project is now awaiting fabrication and delivery before physical inspection and bench testing.

U1 required a 180° rotation in the vendor placement preview, which the user confirmed correcting. The retained `2026-09-20-r2` package applies that offset automatically for future uploads: native KiCad 270° becomes JLCPCB CPL 90°. Do not apply the offset twice.

The exact submitted upload set, order number, quantity and delivery estimate have not been recorded. A separate JLC3DP cover order has not been explicitly confirmed. The r2 package is the corrected reference for future use, not a claim that it was the exact uploaded archive.

Dated package notes and manifests describe their preparation-time state and remain unchanged for provenance. Hardware, resin-cover fit, and electrical/thermal performance remain untested. Follow the documented bench acceptance sequence when the boards arrive.
