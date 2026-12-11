# English Sumi production comparison

Built bus checkout 0422954d2b0fef2a276d79445438c834cd0ea636, served locally under /pj/zudo-bus/. Reference from [the deployed PD site](https://pd.takazudomodular.com/) compared against checkout 01356b8397dfa374002388df7883791248eb1f6c. The PD15 and PD20 viewer responses matched the checked-out reference bytes. Other live pages were identified by SHA-256 response hashes, without assuming the deployed revision.

Read contact sheets left to right in pairs. Each pair places the reference first and the local build second. See [the comparison](comparison.json), [local measurements](bus/report.json) and [reference measurements](pd/report.json) for routes, timestamps, viewport dimensions, CSS, page response hashes and review inputs.

Chromium, English, light and dark system preferences. The viewers retain their own dark canvas. Desktop 1440×900, narrow 375×812, project navigation breakpoint checks 767/768 and 1023/1024 px, viewer checks 760/761 and 1050/1051 px and 900×500/501. The reference uses its own MOSFET record and cooling hardware as layout counterparts to the bus Q3 and protective cover. Products and camera positions differ by design.

Expected no document overflow, English, Sumi and matching system theme for documentation, visible viewer canvas, matching fonts, font sizes, text colors and background colors on body, header and first heading. All 78 pairs passed the language, overflow, and document theme or canvas checks. Measured text and background styles matched in 76 pairs. At 900×500 in both themes the bus viewer uses a 16 px title instead of 24 px so controls and assembly stay visible. The sheets show the compact heading at 500 px and the full heading at 501 px. The initial review found redundant overview headings and an obscured selection in a short viewport. The revised overview, ordering, budget and bench pages show a single title. The short-height sheets show assembled framing, while the browser regression exercises selection. No HTTP 4xx/5xx or page script exception was recorded. PD20 contributes 14 additional viewer screenshots for visual comparison. This evidence covers visual behavior only and gives no physical acceptance.

## Matched screens

Each row contains two pairs, with one pair in the last row when needed. The state names below each sheet follow the same reading order.

![wide0 comparison](wide0.jpg)

bench-1440-dark, bench-1440-light, budget-1440-dark, budget-1440-light, catalog-1440-dark, catalog-1440-light, connector-1440-dark, connector-1440-light

![wide16 comparison](wide16.jpg)

project-1023-dark, project-1023-light, project-1024-dark, project-1024-light, project-1440-dark, project-1440-light, project-767-dark, project-767-light

![wide24 comparison](wide24.jpg)

project-768-dark, project-768-light, search-1440-dark, search-1440-light, short-assembled-900x500-dark, short-assembled-900x500-light, short-assembled-900x501-dark, short-assembled-900x501-light

![wide32 comparison](wide32.jpg)

viewer-assembled-1050-dark, viewer-assembled-1050-light, viewer-assembled-1051-dark, viewer-assembled-1051-light, viewer-assembled-1440-dark, viewer-assembled-1440-light, viewer-assembled-760-dark, viewer-assembled-760-light

![wide40 comparison](wide40.jpg)

viewer-assembled-761-dark, viewer-assembled-761-light, viewer-controls-760-dark, viewer-controls-760-light, viewer-exploded-1440-dark, viewer-exploded-1440-light, viewer-xray-1440-dark, viewer-xray-1440-light

![wide8 comparison](wide8.jpg)

cover-1440-dark, cover-1440-light, landing-1440-dark, landing-1440-light, mosfet-1440-dark, mosfet-1440-light, ordering-1440-dark, ordering-1440-light

![narrow0 comparison](narrow0.jpg)

bench-375-dark, bench-375-light, budget-375-dark, budget-375-light, catalog-375-dark, catalog-375-light, connector-375-dark, connector-375-light

![narrow16 comparison](narrow16.jpg)

ordering-375-dark, ordering-375-light, project-375-dark, project-375-light, search-375-dark, search-375-light, viewer-assembled-375-dark, viewer-assembled-375-light

![narrow24 comparison](narrow24.jpg)

viewer-controls-375-dark, viewer-controls-375-light, viewer-exploded-375-dark, viewer-exploded-375-light, viewer-xray-375-dark, viewer-xray-375-light

![narrow8 comparison](narrow8.jpg)

cover-375-dark, cover-375-light, landing-375-dark, landing-375-light, mosfet-375-dark, mosfet-375-light, nav-375-dark, nav-375-light

![pd20-1440 comparison](pd20-1440.jpg)

viewer-assembled-1440-dark, viewer-assembled-1440-light, viewer-exploded-1440-dark, viewer-exploded-1440-light, viewer-xray-1440-dark, viewer-xray-1440-light

![pd20-375 comparison](pd20-375.jpg)

viewer-assembled-375-dark, viewer-assembled-375-light, viewer-controls-375-dark, viewer-controls-375-light, viewer-exploded-375-dark, viewer-exploded-375-light, viewer-xray-375-dark, viewer-xray-375-light

## Selection and navigation

The [browser report](report.json) records route checks and download hashes. The following screenshots show Q3 after navigating from its component record and resizing across the height breakpoint.

![Q3 at 900 by 500](viewer-900-500.png)
![Q3 at 900 by 501](viewer-900-501.png)
