---
title: "Power Cable Recommendations"
---

Choose one input style for the entire board and check polarity with power disconnected. Connecting another bus or a second source is unsupported.

## Recommended Wire Gauge

The [power budget](/docs/overview/power-budget/) assumes 18 AWG copper (about 0.82 mm²). Confirm the actual cable rating, insulation, temperature, bundling and termination range. The PD15 design targets are 1.2 A on +12 V, 0.8 A on −12 V and 0.5 A on external +5 V across the supply. Include other loads in the total.

## Cable Construction

Label both ends by rail. Wire color alone cannot identify a pin reliably. Use flexible stranded conductors and strain relief. Verify continuity and isolation before connecting the bus.

## Connection Types

### FASTON 250 Terminals

Use compatible insulated female receptacles and the specified crimp tooling. Check the blade thickness and the wire range against the receptacle drawing. The cover leaves the solder tails exposed.

### Screw Terminals

Confirm strip length, wire preparation and torque against the terminal instructions. Check P1 pins 1 and 2 for GND and −12 V, and P2 pins 1 and 2 for +5 V and +12 V.

## Cable Length

### Voltage Drop Calculation

At approximately 21 mΩ/m per conductor, a 0.5 m supply lead and equal return carrying 1.2 A lose about 25 mV combined before contact resistance. With a shared return, calculate its loss separately using the return current. The conservative sum of rail magnitudes is 2.5 A at the PD15 targets, giving about 26 mV in the return alone.

Check the module voltage at the low source limit with warm cables and real contacts. The 200 mV board allocation excludes the harness. See [bench acceptance](/docs/overview/bench-acceptance/).
