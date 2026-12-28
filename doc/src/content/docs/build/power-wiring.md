---
title: 'Wire the supply'
description: 'Choose the supply wires and connect them to one end of the board.'
sidebar_position: 3
---

Wire the supply to one end of the board and check polarity with power disconnected. Never connect a second source to the other end. A chained second board is only a [calculation](../verification/power-budget.md) so far.

## Recommended wire gauge

The [power budget](../verification/power-budget.md) assumes 18 AWG copper (about 0.82 mm²). Confirm the actual cable rating, insulation, temperature, bundling and termination range. The PD15 design targets are 1.2 A on +12 V, 0.8 A on −12 V and 0.5 A on external +5 V across the supply. Include other loads in the total.

## Cable construction

Label both ends by rail. Wire color alone cannot identify a pin reliably. Use flexible stranded conductors and strain relief. Verify continuity and isolation before connecting the bus.

## Screw terminals

Confirm strip length, wire preparation and torque against the terminal instructions. P1 (left) and P7 (right) carry GND on pin 1 and −12 V on pin 2. P2 (left) and P8 (right) carry +5 V on pin 1 and +12 V on pin 2. The unused end is live, so cover it.

## Cable length and voltage drop

At approximately 21 mΩ/m per conductor, a 0.5 m supply lead and equal return carrying 1.2 A lose about 25 mV combined before contact resistance. With a shared return, calculate its loss separately using the return current. The conservative sum of rail magnitudes is 2.5 A at the PD15 targets, giving about 26 mV in the return alone.

Check the module voltage at the low source limit with warm cables and real contacts. The 200 mV board allocation excludes the harness. See [bench acceptance](../verification/bench-acceptance.md).
