#!/usr/bin/env python3
"""Regression checks for the protected power path.

Run with any Python 3 that has kicad-cli on PATH:

    python3 scripts/check-power-path.py

Exports the schematic netlist and fails when a rail path regresses to the r2
faults: series rectifiers between the inputs and the module rails, the retired
local +5 V mode, TVS diodes on the raw inputs, or LED resistors run near their
power rating. Exits 1 on any failure.
"""
import collections
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

# Highest regulated input in a claimed mode (PD15 Board B LDO band, 2026-12 tracker #4).
RAIL_MAX_V = {'+12V rail': 12.48, '-12V rail': 12.37, '+5V rail': 5.20}
# rail: (input net, MOSFET, gate resistor, TVS, bulk capacitor, test point)
RAILS = {
    '+12V rail': ('+12V in', 'Q1', 'R4', 'D1', 'C1', 'TP1'),
    '-12V rail': ('-12V in', 'Q2', 'R5', 'D3', 'C3', 'TP2'),
    '+5V rail': ('+5V in', 'Q3', 'R6', 'D5', 'C4', 'TP3'),
}
# LED, resistor, minimum resistance (ohm), rating (W), LED Vf at low current, rail.
# The Vf values are assumptions below the datasheet figures at 20 mA, so they overstate the current.
LEDS = [('LED1', 'R1', 2200 * 0.99, 0.125, 1.6, '-12V rail'),
        ('LED2', 'R2', 2200 * 0.99, 0.125, 1.6, '+12V rail'),
        ('LED3', 'R3', 1000 * 0.95, 0.125, 2.5, '+5V rail')]
# F1-F3: bus PTCs dropped in r3 because their 0.1 ohm R1max broke the 0.20 V drop budget
# while their 2 A hold could never act before the zudo-pd source protection.
# P3-P6: FASTON tabs replaced in r5 by the same screw terminals at both ends.
RETIRED_REFS = {'P3', 'P4', 'P5', 'P6', 'F1', 'F2', 'F3', 'U1', 'JP1', 'F4', 'D2', 'D4', 'D6', 'D7', 'D8', 'C2', 'TP4', 'TP5'}
# pin: net, identical at the left (P1/P2) and right (P7/P8) inputs
INPUTS = {('P1', 'P7'): {'1': 'GND', '2': '-12V in'}, ('P2', 'P8'): {'1': '+5V in', '2': '+12V in'}}
RETIRED_NETS = {'+5V PSU'}


def main():
    with tempfile.TemporaryDirectory(prefix='zudo-bus-power-path-') as temp:
        out = Path(temp) / 'netlist.xml'
        subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(out),
                        str(ROOT / 'zudo-bus.kicad_sch')], check=True, capture_output=True)
        tree = ET.parse(out)
    pins = collections.defaultdict(dict)
    members = collections.defaultdict(set)
    for net in tree.findall('.//nets/net'):
        name = net.get('name').removeprefix('/in-out/')
        for node in net.findall('node'):
            pins[node.get('ref')][node.get('pin')] = name
            members[name].add(node.get('ref'))
    values = {c.get('ref'): c.findtext('value') for c in tree.findall('.//components/comp')}
    failures = []

    def check(ok, message):
        print(('PASS: ' if ok else 'FAIL: ') + message)
        if not ok:
            failures.append(message)

    present = sorted(RETIRED_REFS & set(values))
    check(not present, 'retired parts are absent' + (': found ' + ', '.join(present) if present else ''))
    check(not RETIRED_NETS & set(members), 'retired local +5 V selector net is absent')
    for refs, expected in INPUTS.items():
        for ref in refs:
            check(pins[ref] == expected, f'{ref} pins carry {expected}')
    for rail, (raw, fet, rgate, tvs, cap, tp) in RAILS.items():
        check({r for r in members[raw] if not r.startswith('P')} == {fet},
              f'{raw} feeds only {fet} (no fuse, TVS, diode or regulator on the raw input)')
        check({pins[fet].get(p) for p in '5678'} == {raw}, f'{fet} drain pins 5-8 are on {raw}')
        check({pins[fet].get(p) for p in '123'} == {rail}, f'{fet} source pins 1-3 are on {rail}')
        gate = pins[fet].get('4')
        check(set(pins[rgate].values()) == {gate, 'GND'}, f'{rgate} pulls {fet} gate to GND')
        check(set(pins[tvs].values()) == {rail, 'GND'}, f'{tvs} is on the protected {rail}')
        check(set(pins[cap].values()) == {rail, 'GND'}, f'{cap} is on the protected {rail}')
        check(set(pins[tp].values()) == {rail}, f'{tp} measures the protected {rail}')
    check(set(pins['D9'].values()) == {pins['Q2'].get('4'), '-12V rail'}, 'D9 clamps Q2 gate to source')
    for led, pin, rail in (('LED1', '1', '-12V rail'), ('LED2', '2', '+12V rail'), ('LED3', '2', '+5V rail')):
        check(pins[led].get(pin) == rail and list(pins[led].values()).count(rail) == 1,
              f"{led} {'cathode' if pin == '1' else 'anode'} (pin {pin}) is on {rail}")
    for led, res, rmin, rating, vf, rail in LEDS:
        current = (RAIL_MAX_V[rail] - vf) / rmin
        power = current ** 2 * rmin
        check(rail in pins[led].values() and power <= 0.5 * rating,
              f'{res} dissipates {power * 1000:.0f} mW at {RAIL_MAX_V[rail]} V ({current * 1000:.1f} mA), within half of {rating * 1000:.0f} mW')
    if failures:
        sys.exit(f'{len(failures)} power-path check(s) failed')
    print('All power-path checks passed.')


if __name__ == '__main__':
    main()
