---
title: "Technical Overview"
---

Technical specifications and design rationale for the zudo-bus board.

For the fitted topology and parts, use the [circuit diagrams](/docs/overview/circuit-diagrams/), [component catalog](/docs/components/) and [integration findings](/docs/overview/integration/). The design is untested and has no validated continuous-current rating.

## System Architecture

```
From PSU (screw terminals, left or right end)
   +12V in ──► Q1 reverse-polarity MOSFET ──► +12V rail ──┐
   -12V in ──► Q2 reverse-polarity MOSFET ──► -12V rail ──┼──► 12 × 16-pin IDC headers
   +5V  in ──► Q3 reverse-polarity MOSFET ──► +5V rail ───┤
   GND ───────────────────────────────────────────────────┘
   (TVS, 10 uF, LED and test point on each protected rail)
```

Overcurrent protection is the zudo-pd source's per-rail protection; the bus has no fuse. The +5 V rail comes only from the supply. The optional on-board AMS1117 +5 V mode and its selector were retired in r3 (2026-12-11).

## Design Rationale

### The Same Screw Terminals at Both Ends

- Wire the supply to whichever end is closer. Feed one end only.
- Bare wire is enough; no special cables or crimp tools are needed.
- The FASTON tabs of r2–r4 were removed because they cost too much.
- The unfed end is live. It can continue to a second board, which is so far only a [calculation](/docs/overview/power-budget/).

### +5V From the Supply Only

zudo-pd provides a regulated +5 V output, so the bus distributes it directly through the same protection as the 12 V rails. Generating +5 V from +12 V on the bus would spend the shared +12 V budget and add regulator heat and stability questions, so r3 removes it.

### Component Selection

All components selected for:

- Mixed SMT and through-hole assembly, pending process confirmation
- Current-rating review (system limits remain unvalidated)
- Thermal-performance review (bench measurements pending)
- Cost effectiveness
