---
title: 'System overview'
description: 'How power flows from the terminals to the headers, and why the board is built this way.'
sidebar_position: 1
---

For the fitted topology and parts, use the [circuit diagrams](./circuit-diagrams.mdx), [component catalog](../components/index.mdx) and [integration findings](../verification/integration.md). The design is untested and has no validated continuous-current rating.

## System architecture

```
From PSU (screw terminals, left or right end)
   +12V in ──► Q1 reverse-polarity MOSFET ──► +12V rail ──┐
   -12V in ──► Q2 reverse-polarity MOSFET ──► -12V rail ──┼──► 12 × 16-pin IDC headers
   +5V  in ──► Q3 reverse-polarity MOSFET ──► +5V rail ───┤
   GND ───────────────────────────────────────────────────┘
   (TVS, 10 uF, LED and test point on each protected rail)
```

Overcurrent protection is the zudo-pd source's per-rail protection; the bus has no fuse. The +5 V rail comes only from the supply.

## Design rationale

### The same screw terminals at both ends

- Wire the supply to whichever end is closer. Feed one end only.
- Bare wire is enough; no special cables or crimp tools are needed.
- The unfed end is live. It can continue to a second board, which is so far only a [calculation](../verification/power-budget.md).

### +5 V from the supply only

zudo-pd provides a regulated +5 V output, so the bus distributes it through the same protection as the 12 V rails. Generating +5 V on the bus would spend the shared +12 V budget and add regulator heat.

### Component selection

All components selected for:

- Mixed SMT and through-hole assembly, pending process confirmation
- Current-rating review (system limits remain unvalidated)
- Thermal-performance review (bench measurements pending)
- Cost effectiveness
