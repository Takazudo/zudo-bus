# r3 prepared, not ordered — r2 order awaiting fabrication

## r3 (2026-12-11): prepared and verified, not ordered

The `2026-12-11-r3` package carries the protected MOSFET power path for the regulated zudo-pd outputs. It passed the repository's export, independent verification and tamper tests. No r3 order has been placed; ordering is the owner's decision. Vendor stock, DFM and placement preview, and all physical tests are pending.

## r2 (2026-09-20): order placed

On 2026-09-20, the user confirmed that the JLCPCB order was placed. The project is now awaiting fabrication and delivery before physical inspection and bench testing.

U1 required a 180° rotation in the vendor placement preview, which the user confirmed correcting. The retained `2026-09-20-r2` package applies that offset automatically for future uploads: native KiCad 270° becomes JLCPCB CPL 90°. Do not apply the offset twice.

The exact submitted upload set, order number, quantity and delivery estimate have not been recorded. A separate JLC3DP cover order has not been explicitly confirmed. The r2 package is the corrected reference for future use, not a claim that it was the exact uploaded archive.

Dated package notes and manifests describe their preparation-time state and remain unchanged for provenance. Hardware, resin-cover fit, and electrical/thermal performance remain untested. Follow the documented bench acceptance sequence when the boards arrive.
