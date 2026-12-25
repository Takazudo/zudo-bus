#!/usr/bin/env python3
"""Copper and voltage budget for the zudo-bus power distribution.

Extracts each power net's copper from a KiCad board as a resistor network,
adds the series parts from a parameter table and reports rail, return and
total loss per claimed mode, input type and load case.

Dependencies: KiCad's ``pcbnew`` Python module and numpy.

    python3 scripts/power-budget.py                    # markdown report, base board
    python3 scripts/power-budget.py --json out.json    # also write machine-readable results
    python3 scripts/power-budget.py --profile base-copper-revised-parts
"""
import argparse
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- constants

RHO_CU_20C = 1.724e-8          # ohm*m, annealed copper (IACS)
ALPHA_CU = 0.00393             # 1/K
OZ_UM = 35.0                   # nominal 1 oz/ft^2 foil thickness
COPPER_TOLERANCE = 0.90        # manager decision: nominal minus 10 %
VIA_PLATING_UM = 18.0          # ASSUMPTION: barrel plating; vendor minimum not confirmed
COPPER_TEMP_C = 60.0           # manager decision: copper resistance evaluated at 60 C
AMBIENT_C = 40.0               # zudo-pd screening ambient
AMBIENT_ALT_C = 50.0
IPC_K_EXTERNAL = 0.048         # IPC-2221 external-layer constant (A, K, mil^2)
PCG_TOL = 1e-9                 # relative residual for the zone-network solver

BUS_ALLOWANCE_V = 0.20
COPPER_RISE_LIMIT_K = 20.0
MOSFET_TJ_LIMIT_C = 100.0
PTC_HOLD_FRACTION = 0.80

HEADERS = [f'J{n}' for n in range(101, 113)]          # current board; archived boards stop at J108
ARCHIVED_HEADERS = HEADERS[:8]
RAIL_PINS = {'+12V': ['9', '10'], '-12V': ['1', '2'], '+5V': ['11', '12']}
GND_PINS = ['3', '4', '5', '6', '7', '8']
RAILS = ['+12V', '-12V', '+5V']

# Return current direction at the module header: +12 V and +5 V loads return
# current into bus GND; -12 V loads draw current out of bus GND.
RETURN_SIGN = {'+12V': 1.0, '-12V': -1.0, '+5V': 1.0}

MODES = {
    'M1': {'label': 'PD15 P15 + Board B, continuous', 'current': {'+12V': 1.2, '-12V': 0.8, '+5V': 0.5}},
    'M2': {'label': 'PD20 Board P r3 + B20, continuous (screen)', 'current': {'+12V': 1.7, '-12V': 1.6, '+5V': 0.3}},
    'M2-T': {'label': 'PD20 20 ms transient (screen, electrical only)', 'current': {'+12V': 2.0, '-12V': 1.9, '+5V': 0.4}},
}

# Source let-through the bus must carry until the source acts.
FAULTS = {
    'PD15 per-rail PTC (3 A trip)': 3.0,
    'PD20 latched trip (~2.1 A)': 2.1,
    '4 A screen (sources outside M1/M2, or a bus PTC trip at 25 C)': 4.0,
}

# ---------------------------------------------------------------- parts

# BHFUSE BSMD1812 2025 table: R1max (ohm), Ihold by ambient (A), Itrip at 25 C.
PTC = {
    'BSMD1812-200-30V': {'r': 0.100, 'r_min': 0.020, 'hold': {25: 2.00, 40: 1.80, 50: 1.66}, 'trip25': 4.0},
    'BSMD1812-150-33V': {'r': 0.160, 'r_min': 0.040, 'hold': {25: 1.50, 40: 1.23, 50: 1.09}, 'trip25': 3.0},
    'BSMD1812-110-33V': {'r': 0.250, 'r_min': 0.045, 'hold': {25: 1.10, 40: 0.92, 50: 0.83}, 'trip25': 2.2},
}

# Forward-voltage models. 'max' is the datasheet limit used for the criterion;
# 'typ' points are read from the datasheet typical curves (log-current,
# linear-voltage interpolation, about +/-0.02 V reading uncertainty).
DIODE = {
    'SM4007PL': {
        'max': {'const': 1.10, 'rated_a': 1.0},
        'typ25': [(0.1, 0.806), (0.2, 0.846), (0.5, 0.900), (1.0, 0.986)],
        'typ100': [(0.1, 0.704), (0.2, 0.745), (0.5, 0.830), (1.0, 0.915)],
        'rth_ja': 180.0,
    },
    'SS14': {
        'max': {'const': 0.55, 'rated_a': 1.0},
        'typ25': [(0.1, 0.336), (0.2, 0.348), (0.5, 0.369), (1.0, 0.394), (2.0, 0.44)],
        'typ100': None,
        'rth_ja': None,
    },
}

# Maximum RDS(on) at 25 C for the stated gate drive, scaled linearly to 100 C.
MOSFET = {
    'AO4407A': {'rds25': 0.013, 'vgs': -10.0, 'ratio125': 15.0 / 11.0},
    'AO4468': {'rds25': 0.017, 'vgs': 10.0, 'ratio125': 24.0 / 17.0},
    # UMW C347462 p.2 gives 12 mOhm. The inherited hot ratio is a sensitivity assumption.
    'AO4409': {'rds25': 0.012, 'vgs': -4.5, 'ratio125': 11.5 / 7.5},
}
MOSFET_TJ_C = 100.0
MOSFET_RTH_JA = 125.0          # ASSUMPTION: datasheet 75 C/W max is for 1 in^2 2 oz; this board has less pad copper

SHUNT_OHM = 0.020              # ASSUMPTION: JP1 shunt, two contacts; shunt part not yet selected

# Off-board harness, information only (manager assumptions).
HARNESS = {
    'lead_m': 0.3, 'lead_ohm_per_m_20c': 0.02095,      # 18 AWG
    'screw_contact_ohm': 0.005,                          # ASSUMPTION per screw clamp
    'ribbon_m': 0.2, 'ribbon_ohm_per_m_20c': 0.2129,     # 28 AWG
    'idc_contact_ohm': 0.020,                            # DEALON C4749189 max, applied at each ribbon end
}
SOURCE_BAND = {'+12V': (11.53, 12.48), '-12V': (11.74, 12.37), '+5V': (4.81, 5.20)}
MODULE_MIN = {'+12V': 11.40, '-12V': 11.40, '+5V': 4.75}   # ASSUMPTION: +/-5 %, no binding standard


def mosfet_r(name):
    m = MOSFET[name]
    factor = 1.0 + (m['ratio125'] - 1.0) * (MOSFET_TJ_C - 25.0) / 100.0
    return m['rds25'] * factor


def diode_v(name, current, model='max'):
    d = DIODE[name]
    if model == 'max':
        return d['max']['const']
    pts = d[model]
    i = max(abs(current), 1e-6)
    xs = [math.log10(p[0]) for p in pts]
    ys = [p[1] for p in pts]
    x = math.log10(i)
    if x <= xs[0]:
        k = 0
    elif x >= xs[-1]:
        k = len(xs) - 2
    else:
        k = max(j for j in range(len(xs) - 1) if xs[j] <= x)
    return ys[k] + (ys[k + 1] - ys[k]) * (x - xs[k]) / (xs[k + 1] - xs[k])


# ---------------------------------------------------------------- profiles
#
# A rail is a chain of copper nets and series parts. The first net starts at
# the input terminal chosen by the input type; its other input terminal is the
# daisy-chain output. The last net ends at the module headers ('load').
# For the revised board only this table needs editing.

def _base_rails(subst):
    def part(ref, default):
        return dict(subst.get(ref, default), ref=ref)
    return {
        '+12V': {
            'input': {'screw': ['P2.2'], 'faston': ['P5.*']},
            'chain': [
                {'net': '+12V in', 'to': ['F1.1']},
                part('F1', {'kind': 'ptc', 'part': 'BSMD1812-200-30V'}),
                {'net': 'Net-(D2-A)', 'from': ['F1.2'], 'to': ['D2.2']},
                part('D2', {'kind': 'diode', 'part': 'SM4007PL'}),
                {'net': '+12V rail', 'from': ['D2.1'], 'to': 'load'},
            ],
        },
        '-12V': {
            'input': {'screw': ['P1.2'], 'faston': ['P3.*']},
            'chain': [
                {'net': '-12V in', 'to': ['F2.1']},
                part('F2', {'kind': 'ptc', 'part': 'BSMD1812-150-33V'}),
                {'net': 'Net-(D4-C)', 'from': ['F2.2'], 'to': ['D4.1']},
                part('D4', {'kind': 'diode', 'part': 'SM4007PL'}),
                {'net': '-12V rail', 'from': ['D4.2'], 'to': 'load'},
            ],
        },
        '+5V': {
            'input': {'screw': ['P2.1'], 'faston': ['P6.*']},
            'chain': [
                {'net': '+5V in', 'to': ['F3.1']},
                part('F3', {'kind': 'ptc', 'part': 'BSMD1812-150-33V'}),
                {'net': 'Net-(D6-A)', 'from': ['F3.2'], 'to': ['D6.2']},
                part('D6', {'kind': 'diode', 'part': 'SM4007PL'}),
                {'net': '+5V PSU', 'from': ['D6.1'], 'to': ['D8.2']},
                part('D8', {'kind': 'diode', 'part': 'SS14'}),
                {'net': 'Net-(D8-K)', 'from': ['D8.1'], 'to': ['JP1.3']},
                part('JP1', {'kind': 'resistor', 'r': SHUNT_OHM, 'note': 'shunt 3-2 (external +5 V)'}),
                {'net': 'Net-(F4-Pad1)', 'from': ['JP1.2'], 'to': ['F4.1']},
                part('F4', {'kind': 'ptc', 'part': 'BSMD1812-110-33V'}),
                {'net': '+5V rail', 'from': ['F4.2'], 'to': 'load'},
            ],
        },
    }


def _revised_rails(second):
    # r3 on: no bus PTC; overcurrent protection is the zudo-pd source (PD15 PTC, PD20 latched OC).
    def rail(inputs, raw, fet, part):
        return {
            'input': inputs,
            'chain': [
                {'net': raw, 'to': [f'{fet}.{n}' for n in '5678']},
                {'kind': 'mosfet', 'part': part, 'ref': fet},
                {'net': raw.replace(' in', ' rail'), 'from': [f'{fet}.{n}' for n in '123'], 'to': 'load'},
            ],
        }
    first, other = ('screw', 'faston') if second['+12V'] == 'P5.*' else ('left', 'right')
    return {
        '+12V': rail({first: ['P2.2'], other: [second['+12V']]}, '+12V in', 'Q1', 'AO4407A'),
        '-12V': rail({first: ['P1.2'], other: [second['-12V']]}, '-12V in', 'Q2', 'AO4468'),
        '+5V': rail({first: ['P2.1'], other: [second['+5V']]}, '+5V in', 'Q3', 'AO4409'),
    }


PROFILES = {
    'base': {
        'board': 'manufacturing/jlcpcb/2026-09-20-r2/source/zudo-bus.kicad_pcb',
        'description': 'September r2 package board (copper as base 9107a8a): SM4007PL series diodes, D8 SS14, JP1 shunt on external +5 V, F4.',
        'rails': _base_rails({}),
        'ground': {'net': 'GND', 'input': {'screw': ['P1.1'], 'faston': ['P4.*']}},
    },
    # Current board: input -> reverse-polarity MOSFET -> rail, the same screw terminals at both ends.
    'revised': {
        'board': 'zudo-bus.kicad_pcb',
        'description': 'r7, twelve headers: AO4407A / AO4468 / AO4409 reverse-polarity MOSFET per rail, no bus PTC; screw terminals P1/P2 (left) and P7/P8 (right).',
        'rails': _revised_rails({'+12V': 'P8.2', '-12V': 'P7.2', '+5V': 'P8.1'}),
        'ground': {'net': 'GND', 'input': {'left': ['P1.1'], 'right': ['P7.1']}},
        'headers': HEADERS,
    },
    # Archived eight-header boards with the same power path and FASTON second input.
    'r4': {
        'board': 'manufacturing/jlcpcb/2026-12-11-r4/source/zudo-bus.kicad_pcb',
        'description': 'r3/r4, eight headers: AO4407A / AO4468 / AO4409 reverse-polarity MOSFET per rail, no bus PTC; screw and FASTON inputs.',
        'rails': _revised_rails({'+12V': 'P5.*', '-12V': 'P3.*', '+5V': 'P6.*'}),
        'ground': {'net': 'GND', 'input': {'screw': ['P1.1'], 'faston': ['P4.*']}},
    },
    # Copper-only preview: base geometry with the planned series parts in the
    # old positions. D8 and F4 become 0-ohm links. Not a model of the revised board.
    'base-copper-revised-parts': {
        'board': 'manufacturing/jlcpcb/2026-09-20-r2/source/zudo-bus.kicad_pcb',
        'description': 'PREVIEW: base copper with BSMD1812-200-30V + MOSFET per rail in the F1-F3 / D2,D4,D6 positions; D8 and F4 as links.',
        'rails': _base_rails({
            'F1': {'kind': 'ptc', 'part': 'BSMD1812-200-30V'},
            'F2': {'kind': 'ptc', 'part': 'BSMD1812-200-30V'},
            'F3': {'kind': 'ptc', 'part': 'BSMD1812-200-30V'},
            'D2': {'kind': 'mosfet', 'part': 'AO4407A'},
            'D4': {'kind': 'mosfet', 'part': 'AO4468'},
            'D6': {'kind': 'mosfet', 'part': 'AO4409'},
            'D8': {'kind': 'resistor', 'r': 0.0, 'note': 'link'},
            'F4': {'kind': 'resistor', 'r': 0.0, 'note': 'link'},
        }),
        'ground': {'net': 'GND', 'input': {'screw': ['P1.1'], 'faston': ['P4.*']}},
    },
}


def part_drop(part, current, model='max'):
    """Voltage across a series part at the given current magnitude."""
    i = abs(current)
    kind = part['kind']
    if kind == 'ptc':
        p = PTC[part['part']]
        return i * p['r']
    if kind == 'diode':
        return diode_v(part['part'], i, 'max' if model == 'max' else model) if i > 0 else 0.0
    if kind == 'mosfet':
        return i * mosfet_r(part['part'])
    return i * part['r']


# ---------------------------------------------------------------- copper model

def copper_rho(temp_c=COPPER_TEMP_C):
    return RHO_CU_20C * (1.0 + ALPHA_CU * (temp_c - 20.0))


class UnionFind:
    def __init__(self):
        self.parent = []

    def add(self):
        self.parent.append(len(self.parent))
        return len(self.parent) - 1

    def find(self, a):
        p = self.parent
        root = a
        while p[root] != root:
            root = p[root]
        while p[a] != root:
            p[a], a = root, p[a]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


class Network:
    """Copper of one net as a resistor network with named ports."""

    def __init__(self, net, thickness_m, rho):
        self.net = net
        self.t = thickness_m
        self.rho = rho
        self.uf = UnionFind()
        self.edges = []          # (a, b, conductance, info)
        self.ports = {}
        self.solved = None

    def node(self):
        return self.uf.add()

    def add_edge(self, a, b, resistance, info):
        if resistance <= 1e-12:
            self.uf.union(a, b)
        else:
            self.edges.append((a, b, 1.0 / resistance, info))

    def finalize(self):
        roots = {}
        for n in range(len(self.uf.parent)):
            r = self.uf.find(n)
            roots.setdefault(r, len(roots))
        self.index = np.array([roots[self.uf.find(n)] for n in range(len(self.uf.parent))], dtype=np.int64)
        self.n = len(roots)
        keep = [(self.index[a], self.index[b], g, info) for a, b, g, info in self.edges if self.index[a] != self.index[b]]
        self.ea = np.array([k[0] for k in keep], dtype=np.int64)
        self.eb = np.array([k[1] for k in keep], dtype=np.int64)
        self.eg = np.array([k[2] for k in keep], dtype=float)
        self.einfo = [k[3] for k in keep]
        self.ekind = np.array([1 if i.get('kind') == 'via' else 0 for i in self.einfo], dtype=np.int8)
        # Via barrels are screened as a conductor of equal cross-section at the plating thickness.
        self.ewidth = np.array([i['area_mm2'] / (VIA_PLATING_UM * 1e-3) if i.get('kind') == 'via' else i.get('width_mm', 1.0) for i in self.einfo], dtype=float)

    def port_index(self, name):
        return self.index[self.ports[name]]

    def solve_ports(self, entry, exits):
        """Unit current leaves at each exit port and returns via entry.

        Returns {exit: potential vector} with the entry node at 0 V; the
        potential is negative along the current path. Voltages are
        resistances in ohm for 1 A.
        """
        ref = self.port_index(entry)
        comp = self._component(ref)
        for name in exits:
            if not comp[self.port_index(name)]:
                raise ValueError(f'{self.net}: port {name} is not connected to {entry}')
            if self.port_index(name) == ref:
                raise ValueError(f'{self.net}: port {name} is shorted to {entry}')
        nodes = np.flatnonzero(comp)
        remap = -np.ones(self.n, dtype=np.int64)
        remap[nodes] = np.arange(len(nodes))
        mask = comp[self.ea] & comp[self.eb]
        a, b, g = remap[self.ea[mask]], remap[self.eb[mask]], self.eg[mask]
        m = len(nodes)
        r = remap[ref]
        out = {}
        rhs = np.zeros((m, len(exits)))
        for k, name in enumerate(exits):
            rhs[remap[self.port_index(name)], k] -= 1.0
            rhs[r, k] += 1.0
        sol = _laplacian_solve(a, b, g, m, r, rhs)
        for k, name in enumerate(exits):
            v = np.zeros(self.n)
            v[nodes] = sol[:, k]
            out[name] = v
        return out

    def _component(self, start):
        adj = [[] for _ in range(self.n)]
        for x, y in zip(self.ea.tolist(), self.eb.tolist()):
            adj[x].append(y)
            adj[y].append(x)
        seen = np.zeros(self.n, dtype=bool)
        stack = [start]
        seen[start] = True
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if not seen[y]:
                    seen[y] = True
                    stack.append(y)
        return seen

    def branch_currents(self, v):
        return self.eg * (v[self.ea] - v[self.eb])


def _dot(x, y):
    # Element-wise sum avoids multithreaded BLAS start-up cost on every 1-D dot product.
    return float(np.multiply(x, y).sum())


def _laplacian_solve(a, b, g, m, ref, rhs):
    """Solve L x = rhs with x[ref] = 0. Use sparse LU for board planes when SciPy is installed."""
    if m <= 4000:
        lap = np.zeros((m, m))
        np.add.at(lap, (a, a), g)
        np.add.at(lap, (b, b), g)
        np.add.at(lap, (a, b), -g)
        np.add.at(lap, (b, a), -g)
        keep = np.ones(m, dtype=bool)
        keep[ref] = False
        x = np.zeros_like(rhs)
        x[keep] = np.linalg.solve(lap[np.ix_(keep, keep)], rhs[keep])
        return x
    if m > 4000:
        try:
            from scipy.sparse import coo_matrix
            from scipy.sparse.linalg import splu
        except ImportError:
            pass
        else:
            rows = np.concatenate((a, b, a, b))
            cols = np.concatenate((a, b, b, a))
            values = np.concatenate((g, g, -g, -g))
            lap = coo_matrix((values, (rows, cols)), shape=(m, m)).tocsc()
            keep = np.arange(m) != ref
            x = np.zeros_like(rhs)
            x[keep] = splu(lap[keep][:, keep]).solve(rhs[keep])
            if np.linalg.norm((lap @ x - rhs)[keep]) > PCG_TOL * np.linalg.norm(rhs):
                raise RuntimeError('Sparse solution failed residual check')
            return x
    diag = np.bincount(a, g, m) + np.bincount(b, g, m)
    diag[ref] = 1.0

    def matvec(x):
        x = x.copy()
        x[ref] = 0.0
        f = g * (x[a] - x[b])
        y = np.bincount(a, f, m) - np.bincount(b, f, m)
        y[ref] = x[ref]
        return y

    out = np.zeros_like(rhs)
    for k in range(rhs.shape[1]):
        bvec = rhs[:, k].copy()
        bvec[ref] = 0.0
        x = np.zeros(m)
        res = bvec - matvec(x)
        z = res / diag
        p = z.copy()
        rz = _dot(res, z)
        norm = math.sqrt(_dot(bvec, bvec))
        for _ in range(200000):
            ap = matvec(p)
            alpha = rz / _dot(p, ap)
            x += alpha * p
            res -= alpha * ap
            if math.sqrt(_dot(res, res)) < PCG_TOL * norm:
                break
            z = res / diag
            rz_new = _dot(res, z)
            p = z + (rz_new / rz) * p
            rz = rz_new
        else:
            raise RuntimeError('PCG did not converge')
        x[ref] = 0.0
        out[:, k] = x
    return out


def _seg_point_distance(p, a, b):
    ab = b - a
    denom = ab @ ab
    s = 0.0 if denom == 0 else max(0.0, min(1.0, ((p - a) @ ab) / denom))
    return float(np.hypot(*(p - (a + s * ab)))), s


def _ring_points(chain):
    return np.array([[chain.CPoint(i).x, chain.CPoint(i).y] for i in range(chain.PointCount())], dtype=float) / 1e6


def rasterize(poly_set, cell_mm):
    """Even-odd rasterisation of a filled zone polygon set at cell centres."""
    rings = []
    for i in range(poly_set.OutlineCount()):
        rings.append(_ring_points(poly_set.Outline(i)))
        for h in range(poly_set.HoleCount(i)):
            rings.append(_ring_points(poly_set.Hole(i, h)))
    allpts = np.vstack(rings)
    x0, y0 = allpts.min(axis=0)
    x1, y1 = allpts.max(axis=0)
    nx = int(math.ceil((x1 - x0) / cell_mm)) + 1
    ny = int(math.ceil((y1 - y0) / cell_mm)) + 1
    xc = x0 + (np.arange(nx) + 0.5) * cell_mm
    yc = y0 + (np.arange(ny) + 0.5) * cell_mm
    toggles = np.zeros((ny, nx + 1), dtype=np.int32)
    for ring in rings:
        p = ring
        q = np.roll(ring, -1, axis=0)
        for (xa, ya), (xb, yb) in zip(p, q):
            if ya == yb:
                continue
            lo, hi = (ya, yb) if ya < yb else (yb, ya)
            rows = np.flatnonzero((yc >= lo) & (yc < hi))
            if len(rows) == 0:
                continue
            xs = xa + (yc[rows] - ya) * (xb - xa) / (yb - ya)
            cols = np.clip(np.ceil((xs - x0) / cell_mm - 0.5).astype(int), 0, nx)
            np.add.at(toggles, (rows, cols), 1)
    inside = (np.cumsum(toggles, axis=1)[:, :nx] % 2) == 1
    return inside, xc, yc


def build_network(board, net, thickness_m, cell_mm=0.25, rho=None):
    """Extract one net's copper on F.Cu/B.Cu as a resistor network.

    Tracks are 1-D segments split at T-junctions and via centres. Pads are
    equipotential nodes; THT pads join both layers. Vias join the layers
    through the plated barrel. Zones are rasterised from their filled polygons.
    """
    import pcbnew as pcb
    rho = copper_rho() if rho is None else rho
    netw = Network(net, thickness_m, rho)
    layers = {pcb.F_Cu: 'F.Cu', pcb.B_Cu: 'B.Cu'}
    tracks = [t for t in board.GetTracks() if t.GetNetname() == net]
    segs = [t for t in tracks if t.GetClass() == 'PCB_TRACK']
    vias = [t for t in tracks if t.GetClass() == 'PCB_VIA']
    if any(t.GetClass() == 'PCB_ARC' for t in tracks):
        raise NotImplementedError(f'{net}: arc tracks are not modelled')
    thickness_board_m = board.GetDesignSettings().GetBoardThickness() * 1e-9

    pads = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() != net:
                continue
            on = [l for l in layers if pad.IsOnLayer(l)]
            if not on:
                continue
            node = netw.node()
            pads.append((fp.GetReference(), pad.GetNumber(), pad, on, node))

    def pad_hits(layer, xy_mm, slack_mm=0.0):
        pt = pcb.VECTOR2I(int(round(xy_mm[0] * 1e6)), int(round(xy_mm[1] * 1e6)))
        return [p[4] for p in pads if layer in p[3] and p[2].HitTest(pt, int(slack_mm * 1e6))]

    via_nodes = []
    seg_ends = {l: [] for l in layers}
    for v in vias:
        xy = np.array([v.GetPosition().x, v.GetPosition().y], dtype=float) / 1e6
        nf, nb = netw.node(), netw.node()
        drill = v.GetDrillValue() * 1e-9
        area = math.pi * drill * VIA_PLATING_UM * 1e-6
        netw.add_edge(nf, nb, rho * thickness_board_m / area, {'kind': 'via', 'xy': xy.tolist(), 'drill_mm': drill * 1e3, 'area_mm2': area * 1e6})
        via_nodes.append((xy, {pcb.F_Cu: nf, pcb.B_Cu: nb}, v.GetWidth(pcb.F_Cu) / 2e6))

    for layer, lname in layers.items():
        lsegs = []
        for s in segs:
            if s.GetLayer() != layer:
                continue
            a = np.array([s.GetStart().x, s.GetStart().y], dtype=float) / 1e6
            b = np.array([s.GetEnd().x, s.GetEnd().y], dtype=float) / 1e6
            lsegs.append([a, b, s.GetWidth() / 1e6, netw.node(), netw.node()])
            seg_ends[layer].extend([(a, lsegs[-1][3]), (b, lsegs[-1][4])])
        # points that may join a segment: other segment endpoints and via centres
        points = []
        for k, (a, b, w, na, nb) in enumerate(lsegs):
            points.append((a, na, k))
            points.append((b, nb, k))
        for xy, nodes, _r in via_nodes:
            points.append((xy, nodes[layer], -1))
        for k, (a, b, w, na, nb) in enumerate(lsegs):
            length = float(np.hypot(*(b - a)))
            splits = []
            for xy, node, owner in points:
                if owner == k:
                    continue
                d, s = _seg_point_distance(xy, a, b)
                if d > w / 2 + 1e-6:
                    continue
                along = s * length
                if along <= w / 2 + 1e-6:
                    netw.uf.union(node, na)
                elif along >= length - w / 2 - 1e-6:
                    netw.uf.union(node, nb)
                else:
                    splits.append((along, node))
            splits.sort()
            chain = [(0.0, na)] + splits + [(length, nb)]
            for (s0, n0), (s1, n1) in zip(chain, chain[1:]):
                seg_len = (s1 - s0) * 1e-3
                r = rho * seg_len / (w * 1e-3 * thickness_m)
                pa = a + (b - a) * (s0 / length if length else 0)
                pb = a + (b - a) * (s1 / length if length else 0)
                netw.add_edge(n0, n1, r, {'kind': 'track', 'layer': lname, 'width_mm': w, 'from': pa.round(3).tolist(), 'to': pb.round(3).tolist(), 'length_mm': s1 - s0})
            for end, node in ((a, na), (b, nb)):
                for pn in pad_hits(layer, end):
                    netw.uf.union(node, pn)
        for xy, nodes, _r in via_nodes:
            for pn in pad_hits(layer, xy):
                netw.uf.union(nodes[layer], pn)

    for zone in board.Zones():
        if zone.GetNetname() != net:
            continue
        for layer, lname in layers.items():
            if not zone.IsOnLayer(layer):
                continue
            inside, xc, yc = rasterize(zone.GetFilledPolysList(layer), cell_mm)
            ids = -np.ones(inside.shape, dtype=np.int64)
            for (iy, ix) in zip(*np.nonzero(inside)):
                ids[iy, ix] = netw.node()
            r_sheet = rho / thickness_m
            for (iy, ix) in zip(*np.nonzero(inside)):
                if ix + 1 < inside.shape[1] and inside[iy, ix + 1]:
                    netw.add_edge(ids[iy, ix], ids[iy, ix + 1], r_sheet, {'kind': 'zone', 'layer': lname, 'width_mm': cell_mm, 'from': [round(xc[ix], 3), round(yc[iy], 3)], 'to': [round(xc[ix + 1], 3), round(yc[iy], 3)], 'length_mm': cell_mm})
                if iy + 1 < inside.shape[0] and inside[iy + 1, ix]:
                    netw.add_edge(ids[iy, ix], ids[iy + 1, ix], r_sheet, {'kind': 'zone', 'layer': lname, 'width_mm': cell_mm, 'from': [round(xc[ix], 3), round(yc[iy], 3)], 'to': [round(xc[ix], 3), round(yc[iy + 1], 3)], 'length_mm': cell_mm})

            def cells_near(xy, radius):
                ix0 = np.searchsorted(xc, xy[0] - radius)
                ix1 = np.searchsorted(xc, xy[0] + radius)
                iy0 = np.searchsorted(yc, xy[1] - radius)
                iy1 = np.searchsorted(yc, xy[1] + radius)
                for iy in range(iy0, iy1):
                    for ix in range(ix0, ix1):
                        if ids[iy, ix] >= 0:
                            yield iy, ix

            for ref, num, pad, on, pn in pads:
                if layer not in on:
                    continue
                bb = pad.GetBoundingBox()
                center = np.array([bb.GetCenter().x, bb.GetCenter().y], dtype=float) / 1e6
                radius = max(bb.GetWidth(), bb.GetHeight()) / 2e6 + cell_mm
                for iy, ix in cells_near(center, radius):
                    if pad.HitTest(pcb.VECTOR2I(int(xc[ix] * 1e6), int(yc[iy] * 1e6)), int(cell_mm * 1e6)):
                        netw.uf.union(ids[iy, ix], pn)
            for xy, nodes, r in via_nodes:
                for iy, ix in cells_near(xy, r + cell_mm):
                    if math.hypot(xc[ix] - xy[0], yc[iy] - xy[1]) <= r + cell_mm / 2:
                        netw.uf.union(ids[iy, ix], nodes[layer])
            # Track endpoints on a zone layer join the zone cell under them;
            # the track's own parallel conduction over the zone is ignored.
            for xy, node in seg_ends[layer]:
                for iy, ix in cells_near(xy, cell_mm):
                    if abs(xc[ix] - xy[0]) <= cell_mm / 2 and abs(yc[iy] - xy[1]) <= cell_mm / 2:
                        netw.uf.union(ids[iy, ix], node)
    netw.pads = pads
    return netw


def define_port(netw, name, specs):
    """A port joins the listed pads ('REF.NUM' or 'REF.*') into one node."""
    nodes = []
    for spec in specs:
        ref, num = spec.split('.')
        hit = [p[4] for p in netw.pads if p[0] == ref and (num == '*' or p[1] == num)]
        if not hit:
            raise ValueError(f'{netw.net}: no pad {spec}')
        nodes.extend(hit)
    for n in nodes[1:]:
        netw.uf.union(nodes[0], n)
    netw.ports[name] = nodes[0]


# ---------------------------------------------------------------- budget

def ipc_rise(current, width_mm, thickness_m):
    """IPC-2221 external-layer temperature rise (screen only)."""
    if current <= 0:
        return 0.0
    area_mil2 = (width_mm / 0.0254) * (thickness_m * 1e3 / 0.0254)
    return (current / (IPC_K_EXTERNAL * area_mil2 ** 0.725)) ** (1 / 0.44)


class Budget:
    def __init__(self, board, profile, thickness_m, cell_mm=0.25):
        self.profile = profile
        self.t = thickness_m
        self.headers = profile.get('headers', ARCHIVED_HEADERS)
        self.kinds = list(profile['ground']['input'])
        self.nets = {}
        self.rails = {}
        for rail, spec in profile['rails'].items():
            self.rails[rail] = self._build_chain(board, rail, spec, cell_mm)
        g = profile['ground']
        gw = build_network(board, g['net'], thickness_m, cell_mm)
        for kind, pads in g['input'].items():
            define_port(gw, 'in:' + kind, pads)
        for h in self.headers:
            define_port(gw, h, [f'{h}.{p}' for p in GND_PINS])
        gw.finalize()
        self.ground = {}
        for kind in g['input']:
            other = [k for k in g['input'] if k != kind]
            self.ground[kind] = gw.solve_ports('in:' + kind, self.headers + ['in:' + o for o in other])
        self.gnet = gw

    def _build_chain(self, board, rail, spec, cell_mm):
        out = []
        for k, item in enumerate(spec['chain']):
            if 'net' not in item:
                out.append({'part': item})
                continue
            nw = build_network(board, item['net'], self.t, cell_mm)
            if k == 0:
                for kind, pads in spec['input'].items():
                    define_port(nw, 'in:' + kind, pads)
                define_port(nw, 'out', item['to'])
                nw.finalize()
                sol = {}
                for kind in spec['input']:
                    other = ['in:' + o for o in spec['input'] if o != kind]
                    sol[kind] = nw.solve_ports('in:' + kind, ['out'] + other)
                out.append({'net': nw, 'first': True, 'sol': sol})
            elif item['to'] == 'load':
                define_port(nw, 'in', item['from'])
                for h in self.headers:
                    define_port(nw, h, [f'{h}.{p}' for p in RAIL_PINS[rail]])
                nw.finalize()
                out.append({'net': nw, 'load': True, 'sol': nw.solve_ports('in', self.headers)})
            else:
                define_port(nw, 'in', item['from'])
                define_port(nw, 'out', item['to'])
                nw.finalize()
                out.append({'net': nw, 'sol': nw.solve_ports('in', ['out'])})
        return out

    # -- resistances ---------------------------------------------------------
    def rail_copper(self, rail, kind):
        """Copper resistance matrix: {header: ohm} with all current at one header."""
        chain = self.rails[rail]
        series = 0.0
        for item in chain:
            if 'net' not in item:
                continue
            nw = item['net']
            if item.get('first'):
                v = item['sol'][kind]['out']
                series += -v[nw.port_index('out')]
            elif item.get('load'):
                pass
            else:
                v = item['sol']['out']
                series += -v[nw.port_index('out')]
        load = chain[-1]
        nw = load['net']
        mat = np.array([[-load['sol'][h][nw.port_index(k)] for h in self.headers] for k in self.headers])
        return series, mat

    def ground_matrix(self, kind):
        nw = self.gnet
        return np.array([[-self.ground[kind][h][nw.port_index(k)] for h in self.headers] for k in self.headers])

    def chain_through(self, rail, kind):
        item = self.rails[rail][0]
        nw = item['net']
        other = [k for k in self.profile['rails'][rail]['input'] if k != kind][0]
        return -item['sol'][kind]['in:' + other][nw.port_index('in:' + other)]

    def ground_chain_through(self, kind):
        other = [k for k in self.profile['ground']['input'] if k != kind][0]
        return -self.ground[kind]['in:' + other][self.gnet.port_index('in:' + other)]

    def parts(self, rail):
        return [item['part'] for item in self.rails[rail] if 'part' in item]

    # -- evaluation ----------------------------------------------------------
    def evaluate(self, currents, kind, distribution, return_case, model='max'):
        """distribution: weight per header (sums to 1) applied to every rail."""
        w = np.asarray(distribution, dtype=float)
        result = {}
        gmat = self.ground_matrix(kind)
        if return_case == 'magnitude':
            ret = sum(abs(currents[r]) for r in RAILS)
        else:
            ret = sum(RETURN_SIGN[r] * currents[r] for r in RAILS)
        gdrop = gmat @ (w * ret)
        for rail in RAILS:
            i = currents[rail]
            series, mat = self.rail_copper(rail, kind)
            copper = series * i + mat @ (w * i)
            parts = sum(part_drop(p, i, model) for p in self.parts(rail))
            if return_case == 'magnitude':
                gd = np.abs(gdrop)
            else:
                gd = gdrop * RETURN_SIGN[rail]
            active = w > 0
            total = copper + parts + gd
            k = int(np.argmax(np.where(active, total, -np.inf)))
            result[rail] = {
                'header': self.headers[k], 'copper_v': float(copper[k]), 'parts_v': float(parts),
                'return_v': float(gd[k]), 'total_v': float(total[k]),
                'bus_v': float(copper[k] + gd[k] + parts),
            }
        return result

    def segment_heating(self, rail, kind, current, header_weights):
        """Worst copper segments for one rail at the given current."""
        w = np.asarray(header_weights, dtype=float) * current
        rows = []
        for item in self.rails[rail]:
            if 'net' not in item:
                continue
            nw = item['net']
            if item.get('first'):
                v = item['sol'][kind]['out'] * current
            elif item.get('load'):
                v = sum(item['sol'][h] * w[k] for k, h in enumerate(self.headers))
            else:
                v = item['sol']['out'] * current
            rows.extend(_rows(nw, v, self.t))
        return rows

    def ground_heating(self, kind, return_current, header_weights):
        w = np.asarray(header_weights, dtype=float) * return_current
        v = sum(self.ground[kind][h] * w[k] for k, h in enumerate(self.headers))
        return _rows(self.gnet, v, self.t)


# Series segments can differ by roundoff across BLAS builds. Keep the first
# tied location in board order without rounding the actual reported results.
RISE_TIE_K = 1e-9


def hottest_index(rise, mask):
    peak = np.max(rise[mask])
    return int(np.flatnonzero(mask & (rise >= peak - RISE_TIE_K))[0])


def _rows(nw, v, t):
    """Worst copper element and worst via of one net, both ranked by screened rise."""
    cur = np.abs(nw.branch_currents(v))
    if not len(cur):
        return []
    via = nw.ekind == 1
    rise = ipc_rise_array(cur, nw.ewidth, np.where(via, VIA_PLATING_UM * 1e-6, t))
    rows = []
    for mask, key in ((~via, rise), (via, rise)):
        if not mask.any():
            continue
        k = hottest_index(key, mask)
        info = nw.einfo[k]
        row = {'net': nw.net, 'kind': info['kind'], 'current_a': float(cur[k]), 'rise_k': float(rise[k])}
        if info['kind'] == 'via':
            row.update({'at': info['xy'], 'width_mm': info['drill_mm']})
            row['branches'] = [
                {'at': nw.einfo[j]['xy'], 'current_a': float(cur[j]), 'rise_k': float(rise[j])}
                for j in np.flatnonzero(via)
            ]
        else:
            row.update({'layer': info['layer'], 'at': info['from'], 'to': info['to'], 'width_mm': info['width_mm'], 'a_per_mm': float(cur[k]) / info['width_mm']})
        rows.append(row)
    return rows


def ipc_rise_array(current, width_mm, thickness_m):
    area_mil2 = (width_mm / 0.0254) * (thickness_m * 1e3 / 0.0254)
    return (current / (IPC_K_EXTERNAL * area_mil2 ** 0.725)) ** (1 / 0.44)


# ---------------------------------------------------------------- report

def load_cases(headers):
    singles = {header: [float(k == j) for j in range(len(headers))] for k, header in enumerate(headers)}
    return {**singles, 'equal': [1.0 / len(headers)] * len(headers)}


LINK_LEAD_M = 0.3              # ASSUMPTION: 18 AWG link between two chained boards


def chained_pair(budget, currents):
    """Loss from the source terminals to the worst header of a second board fed through the first.

    The second board is wired from the first board's opposite end, so its rails pass their own MOSFETs
    but not the first board's. All load sits on the second board, which is the worst split of one source.
    'bus_v' is PCB copper and parts of both boards; 'link_v' is the wire and two screw clamps per conductor.
    """
    out = {}
    ret = sum(abs(currents[r]) for r in RAILS)
    link = LINK_LEAD_M * HARNESS['lead_ohm_per_m_20c'] * copper_rho() / RHO_CU_20C + 2 * HARNESS['screw_contact_ohm']
    for kind in budget.kinds:
        single = [budget.evaluate(currents, kind, w, 'magnitude') for w in load_cases(budget.headers).values()]
        out[kind] = {}
        for rail in RAILS:
            worst = max((case[rail] for case in single), key=lambda row: row['total_v'])
            through = currents[rail] * budget.chain_through(rail, kind) + ret * budget.ground_chain_through(kind)
            bus = through + worst['total_v']
            out[kind][rail] = {'header': worst['header'], 'first_board_v': through, 'second_board_v': worst['total_v'],
                               'bus_v': bus, 'link_v': (currents[rail] + ret) * link,
                               'total_v': bus + (currents[rail] + ret) * link}
    return out


def resistance_extremes(budget, kind):
    """Legacy report labels only. Thermal extrema need not coincide with these."""
    cases = {}
    for rail in RAILS:
        series, mat = budget.rail_copper(rail, kind)
        diag = np.diag(mat) + series + np.diag(budget.ground_matrix(kind))
        cases[rail] = {'nearest': budget.headers[np.argmin(diag)], 'farthest': budget.headers[np.argmax(diag)]}
    return cases


def run(profile_name, board_path=None, cell_mm=0.25, refill=True):
    import pcbnew as pcb
    profile = PROFILES[profile_name]
    path = Path(board_path) if board_path else ROOT / profile['board']
    board = pcb.LoadBoard(str(path))
    if board is None:
        raise ValueError(f'KiCad failed to load {path}')
    if refill:
        pcb.ZONE_FILLER(board).Fill(board.Zones())
    results = {'profile': profile_name, 'description': profile['description'], 'board': str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
               'headers': profile.get('headers', ARCHIVED_HEADERS), 'inputs': list(profile['ground']['input']),
               'assumptions': assumptions(), 'copper': {}}
    for label, oz in (('2oz', 2.0), ('1oz', 1.0)):
        t = OZ_UM * oz * COPPER_TOLERANCE * 1e-6
        budget = Budget(board, profile, t, cell_mm)
        results['copper'][label] = evaluate_all(budget, t)
    results['baseline_5v'] = baseline_5v(profile)
    results['ptc'] = ptc_screen(profile)
    results['mosfet'] = mosfet_screen(profile)
    return results


def evaluate_all(budget, t):
    out = {'thickness_um': t * 1e6, 'resistance': {}, 'modes': {}, 'heating': {}, 'faults': {}, 'chain': {}}
    for kind in budget.kinds:
        res = {}
        for rail in RAILS:
            series, mat = budget.rail_copper(rail, kind)
            res[rail] = {'series_ohm': series, 'header_ohm': {h: float(mat[k, k]) for k, h in enumerate(budget.headers)},
                         'chain_through_ohm': budget.chain_through(rail, kind)}
        g = budget.ground_matrix(kind)
        res['GND'] = {'header_ohm': {h: float(g[k, k]) for k, h in enumerate(budget.headers)}, 'chain_through_ohm': budget.ground_chain_through(kind)}
        out['resistance'][kind] = res
        extremes = resistance_extremes(budget, kind)
        out.setdefault('cases', {})[kind] = extremes
        for mode, m in MODES.items():
            currents = m['current']
            returns = out['modes'].setdefault(mode, {}).setdefault(kind, {})
            for ret in ('magnitude', 'signed'):
                cases = {case: budget.evaluate(currents, kind, w, ret) for case, w in load_cases(budget.headers).items()}
                for label in ('nearest', 'farthest'):
                    cases[label] = {rail: cases[extremes[rail][label]][rail] for rail in RAILS}
                returns[ret] = cases
            screen_loads(out, budget, kind, mode, currents)
        for name, amps in FAULTS.items():
            screen_loads(out, budget, kind, name, dict.fromkeys(RAILS, amps), fault=True)
        typ = {case: 5.0 - budget.evaluate(MODES['M1']['current'], kind, w, 'magnitude',
                                           model='typ25')['+5V']['total_v']
               for case, w in load_cases(budget.headers).items()}
        typ.update({label: typ[header] for label, header in extremes['+5V'].items()})
        out.setdefault('typ5v', {})[kind] = typ
    if budget.kinds == ['left', 'right']:
        out['chain'] = {mode: chained_pair(budget, m['current']) for mode, m in MODES.items()}
    return out


def screen_loads(out, budget, kind, name, currents, fault=False):
    """Compare simultaneous operating loads or independent one-rail faults."""
    summary = out['faults' if fault else 'heating'].setdefault(name, {})
    cases = out.setdefault('screens', {}).setdefault(name, {}).setdefault(kind, {})
    # Each fault uses the same single-rail return, so solve GND once per distribution.
    ret = next(iter(currents.values())) if fault else sum(map(abs, currents.values()))
    for case, w in load_cases(budget.headers).items():
        rows = budget.ground_heating(kind, ret, w)
        losses = {}
        for rail in RAILS:
            rows.extend(budget.segment_heating(rail, kind, currents[rail], w))
            if fault:
                isolated = dict.fromkeys(RAILS, 0.0)
                isolated[rail] = currents[rail]
                losses[rail] = budget.evaluate(isolated, kind, w, 'magnitude')[rail]
        for row in rows:
            row.update(input=kind, case=case)
        cases[case] = {'elements': rows, 'return_a': ret}
        if fault:
            cases[case]['single_rail_losses'] = losses
        _merge(summary, rows)


def _merge(store, rows):
    """Keep, per net, the hottest copper element and via over all cases and inputs."""
    for r in rows:
        slot = store.setdefault(r['net'], {})
        key = 'via' if r['kind'] == 'via' else 'copper'
        metric = 'rise_k'
        if key not in slot or r[metric] > slot[key][metric] + RISE_TIE_K:
            slot[key] = r


def baseline_5v(profile):
    """External +5 V parts drop at 5.00 V / 0.5 A from datasheet curves, before copper."""
    out = {}
    parts = [item for item in profile['rails']['+5V']['chain'] if 'net' not in item]
    if not any(p['kind'] == 'diode' for p in parts):
        return None
    for model in ('typ25', 'typ100'):
        drops = {}
        for p in parts:
            if p['kind'] == 'diode':
                if DIODE[p['part']].get(model) is None:
                    drops[p['ref']] = diode_v(p['part'], 0.5, 'typ25')
                else:
                    drops[p['ref']] = diode_v(p['part'], 0.5, model)
        out[model] = {'diodes_v': drops, 'after_diodes_v': 5.0 - sum(drops.values())}
    resistive = sum(part_drop(p, 0.5, 'max') for p in parts if p['kind'] != 'diode')
    out['resistive_parts_v'] = resistive
    return out


def ptc_screen(profile):
    rows = []
    for rail in RAILS:
        for p in profile['rails'][rail]['chain']:
            if p.get('kind') != 'ptc':
                continue
            spec = PTC[p['part']]
            for mode, m in MODES.items():
                if mode == 'M2-T':
                    continue
                i = m['current'][rail]
                rows.append({'rail': rail, 'ref': p['ref'], 'part': p['part'], 'mode': mode, 'current_a': i,
                             'limit_40c_a': PTC_HOLD_FRACTION * spec['hold'][40], 'limit_50c_a': PTC_HOLD_FRACTION * spec['hold'][50],
                             'pass_40c': i <= PTC_HOLD_FRACTION * spec['hold'][40], 'pass_50c': i <= PTC_HOLD_FRACTION * spec['hold'][50]})
    return rows


def mosfet_screen(profile):
    rows = []
    for rail in RAILS:
        for p in profile['rails'][rail]['chain']:
            if p.get('kind') == 'diode':
                d = DIODE[p['part']]
                for mode, m in MODES.items():
                    i = m['current'][rail]
                    rows.append({'rail': rail, 'ref': p['ref'], 'part': p['part'], 'mode': mode, 'current_a': i,
                                 'rated_a': d['max']['rated_a'], 'over_rating': i > d['max']['rated_a'],
                                 'power_w': i * diode_v(p['part'], i, 'max'),
                                 'tj_c': AMBIENT_C + i * diode_v(p['part'], i, 'max') * d['rth_ja'] if d['rth_ja'] else None})
            if p.get('kind') != 'mosfet':
                continue
            r = mosfet_r(p['part'])
            for mode, m in MODES.items():
                i = m['current'][rail]
                for ta in (AMBIENT_C, AMBIENT_ALT_C):
                    pw = i * i * r
                    rows.append({'rail': rail, 'ref': p['ref'], 'part': p['part'], 'mode': mode, 'ambient_c': ta, 'current_a': i,
                                 'rds_ohm': r, 'power_w': pw, 'tj_c': ta + pw * MOSFET_RTH_JA, 'pass': ta + pw * MOSFET_RTH_JA <= MOSFET_TJ_LIMIT_C})
            for name, amps in FAULTS.items():
                # Fault rows are judged against the 150 C absolute maximum, not the 100 C operating criterion.
                pw = amps * amps * r
                rows.append({'rail': rail, 'ref': p['ref'], 'part': p['part'], 'mode': 'fault: ' + name, 'ambient_c': AMBIENT_C, 'current_a': amps,
                             'rds_ohm': r, 'power_w': pw, 'tj_c': AMBIENT_C + pw * MOSFET_RTH_JA, 'pass': AMBIENT_C + pw * MOSFET_RTH_JA <= 150.0})
    return rows


def assumptions():
    return {
        'copper_temp_c': COPPER_TEMP_C, 'rho_ohm_m': copper_rho(), 'copper_tolerance': COPPER_TOLERANCE,
        'via_plating_um': VIA_PLATING_UM, 'mosfet_tj_c': MOSFET_TJ_C, 'mosfet_rth_ja': MOSFET_RTH_JA,
        'shunt_ohm': SHUNT_OHM, 'harness': HARNESS, 'source_band': SOURCE_BAND, 'module_min': MODULE_MIN,
    }


def end_to_end(results, label='2oz', kind=None, mode='M1'):
    """Information only: worst load-end voltage from the low end of the source band."""
    rho20 = RHO_CU_20C
    rows = {}
    headers = results['headers']
    kind = kind or results['inputs'][0]
    modes = results['copper'][label]['modes'][mode][kind]['magnitude']
    for rail in RAILS:
        i = MODES[mode]['current'][rail]
        lead = HARNESS['lead_m'] * HARNESS['lead_ohm_per_m_20c'] * copper_rho(AMBIENT_C) / rho20
        ret_i = sum(abs(MODES[mode]['current'][r]) for r in RAILS)
        harness = i * (lead + HARNESS['screw_contact_ohm']) + ret_i * (lead + HARNESS['screw_contact_ohm'])
        per_header = i / len(headers)
        ribbon_c = HARNESS['ribbon_m'] * HARNESS['ribbon_ohm_per_m_20c'] * copper_rho(AMBIENT_C) / rho20
        rail_path = (ribbon_c + 2 * HARNESS['idc_contact_ohm']) / 2      # two conductors per rail
        gnd_path = (ribbon_c + 2 * HARNESS['idc_contact_ohm']) / 6       # six GND conductors
        ribbon = per_header * rail_path + ret_i / len(headers) * gnd_path
        bus = max(modes[c][rail]['total_v'] for c in load_cases(headers))
        low = SOURCE_BAND[rail][0]
        load = low - harness - bus - ribbon
        rows[rail] = {'source_min_v': low, 'harness_v': harness, 'bus_v': bus, 'ribbon_v': ribbon, 'load_end_v': load,
                      'module_min_v': MODULE_MIN[rail], 'margin_v': load - MODULE_MIN[rail]}
    return rows


def fmt_mv(v):
    return f'{v * 1000:.0f}'


def markdown(results):
    lines = []
    add = lines.append
    add(f"Profile `{results['profile']}`: {results['description']}")
    add('')
    for label, data in results['copper'].items():
        add(f"### Copper {label} ({data['thickness_um']:.1f} um modelled after tolerance, {COPPER_TEMP_C:.0f} C)")
        add('')
        add('Copper-only resistance, input terminal to header (rail path, mOhm), with GND return:')
        add('')
        add('| Input | Rail | Series nets | Nearest header | Farthest header | GND nearest–farthest | Chain-through rail / GND |')
        add('| --- | --- | ---: | --- | --- | --- | --- |')
        for kind, res in data['resistance'].items():
            cases = data['cases'][kind]
            for rail in RAILS:
                r = res[rail]
                n, f = cases[rail]['nearest'], cases[rail]['farthest']
                gh = res['GND']['header_ohm']
                add(f"| {kind} | {rail} | {r['series_ohm'] * 1e3:.1f} | {n} {r['header_ohm'][n] * 1e3:.1f} | {f} {r['header_ohm'][f] * 1e3:.1f} | "
                    f"{min(gh.values()) * 1e3:.1f}–{max(gh.values()) * 1e3:.1f} | {r['chain_through_ohm'] * 1e3:.1f} / {res['GND']['chain_through_ohm'] * 1e3:.1f} |")
        add('')
        add('Bus loss (mV) against the 200 mV rail+return allocation, worst header of each case, return as the sum of rail magnitudes (signed-balanced in brackets). Parts use the profile limits and assumed temperature scaling.')
        add('')
        add('| Mode | Input | Rail | Case | Copper | Parts | Return | Total | Result |')
        add('| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |')
        for mode, kinds in data['modes'].items():
            for kind, rets in kinds.items():
                for rail in RAILS:
                    for case in load_cases(results['headers']):
                        r = rets['magnitude'][case][rail]
                        s = rets['signed'][case][rail]
                        verdict = 'pass' if r['total_v'] <= BUS_ALLOWANCE_V else 'FAIL'
                        add(f"| {mode} | {kind} | {rail} | {case} ({r['header']}) | {fmt_mv(r['copper_v'])} | {fmt_mv(r['parts_v'])} | "
                            f"{fmt_mv(r['return_v'])} ({fmt_mv(s['return_v'])}) | {fmt_mv(r['total_v'])} ({fmt_mv(s['total_v'])}) | {verdict} |")
        add('')
        cols = list(data['heating']) + list(data['faults'])
        names = [f'{m} ({"/".join(f"{x:g}" for x in MODES[m]["current"].values())} A)' for m in data['heating']] + [f'{FAULTS[f]:g} A fault' for f in data['faults']]
        nets = sorted({n for d in list(data['heating'].values()) + list(data['faults'].values()) for n in d})
        add('Worst copper rise per net in K from the IPC-2221 external screen. We evaluate '
            'each header individually and equal shares, both inputs. Faults use one rail at a time with its return. These steady-state screens do not predict pulse temperatures or source clearing times.')
        add('')
        add('| Net | ' + ' | '.join(names) + ' |')
        add('| --- |' + ' ---: |' * len(names))
        for net in nets:
            cells = []
            for c in cols:
                src = data['heating'].get(c, data['faults'].get(c, {}))
                r = src.get(net, {}).get('copper')
                cells.append('–' if r is None else f"{r['rise_k']:.1f} ({r['width_mm']:.2f} mm, {r['current_a']:.2f} A)")
            add(f'| {net} | ' + ' | '.join(cells) + ' |')
        add('')
        add(f'Hottest via per net, assuming {VIA_PLATING_UM:.0f} µm plating. Cells show current in A, rise in K, coordinates in mm, input and distribution.')
        add('')
        add('| Net | ' + ' | '.join(names) + ' |')
        add('| --- |' + ' ---: |' * len(names))
        for net in nets:
            cells = []
            for c in cols:
                src = data['heating'].get(c, data['faults'].get(c, {}))
                r = src.get(net, {}).get('via')
                cells.append('–' if r is None else f"{r['current_a']:.2f} / {r['rise_k']:.1f} at ({r['at'][0]}, {r['at'][1]}) {r['input']} {r['case']}")
            add(f'| {net} | ' + ' | '.join(cells) + ' |')
        add('')
        if data['chain']:
            add('Chained pair: the second board is fed from the first board\'s opposite terminals and carries the whole load. The bus column covers both PCBs '
                f"against the same 200 mV; the link column adds {LINK_LEAD_M:g} m of 18 AWG and two screw clamps per conductor.")
            add('')
            add('| Mode | First board fed at | Rail | First board | Second board | Bus | Link | Total | Bus only | With link |')
            add('| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |')
            for mode, kinds in data['chain'].items():
                for kind, rails in kinds.items():
                    for rail, r in rails.items():
                        verdict = ['pass' if r[k] <= BUS_ALLOWANCE_V else 'FAIL' for k in ('bus_v', 'total_v')]
                        add(f"| {mode} | {kind} | {rail} | {fmt_mv(r['first_board_v'])} | {fmt_mv(r['second_board_v'])} ({r['header']}) | {fmt_mv(r['bus_v'])} | "
                            f"{fmt_mv(r['link_v'])} | {fmt_mv(r['total_v'])} | {verdict[0]} | {verdict[1]} |")
            add('')
        t5 = data.get('typ5v')
        if t5:
            add('External +5 V delivered at 5.00 V input, 0.5 A, datasheet typical diode curves at 25 C, any PTC at R1max, copper, return as above:')
            add('')
            add('| Input | Nearest | Farthest | Equal shares |')
            add('| --- | ---: | ---: | ---: |')
            for kind, row in t5.items():
                add(f"| {kind} | {row['nearest']:.2f} V | {row['farthest']:.2f} V | {row['equal']:.2f} V |")
            add('')
    if results['ptc']:
        add('### PTC hold screen (claimed current ≤ 0.8 × Ihold)')
        add('')
        add('| Rail | Ref | Part | Mode | Current | Limit 40 C | Limit 50 C | Result |')
        add('| --- | --- | --- | --- | ---: | ---: | ---: | --- |')
        for r in results['ptc']:
            add(f"| {r['rail']} | {r['ref']} | {r['part']} | {r['mode']} | {r['current_a']:.2f} | {r['limit_40c_a']:.2f} | {r['limit_50c_a']:.2f} | "
                f"{'pass' if r['pass_40c'] and r['pass_50c'] else ('pass at 40 C only' if r['pass_40c'] else 'FAIL')} |")
        add('')
    if results['mosfet']:
        add('### Series semiconductor screen')
        add('')
        add('| Rail | Ref | Part | Mode | Ambient | Current | R or rating | Power | Tj / result |')
        add('| --- | --- | --- | --- | ---: | ---: | --- | ---: | --- |')
        for r in results['mosfet']:
            if 'rds_ohm' in r:
                add(f"| {r['rail']} | {r['ref']} | {r['part']} | {r['mode']} | {r['ambient_c']:.0f} C | {r['current_a']:.2f} | {r['rds_ohm'] * 1e3:.1f} mOhm | "
                    f"{r['power_w'] * 1e3:.0f} mW | {r['tj_c']:.0f} C {'pass' if r['pass'] else 'FAIL'} |")
            else:
                add(f"| {r['rail']} | {r['ref']} | {r['part']} | {r['mode']} | – | {r['current_a']:.2f} | {r['rated_a']:.1f} A rated | "
                    f"{r['power_w'] * 1e3:.0f} mW | {'OVER RATING' if r['over_rating'] else 'within rating'}"
                    + (f", Tj ≈ {r['tj_c']:.0f} C at 40 C (datasheet RθJA)" if r['tj_c'] else '') + ' |')
        add('')
    b = results['baseline_5v']
    b = b or {}
    if b:
        add('### External +5 V at 5.00 V / 0.5 A, datasheet typical curves')
        add('')
        for model in ('typ25', 'typ100'):
            d = b[model]
            parts = ', '.join(f"{k} {v:.3f} V" for k, v in d['diodes_v'].items())
            add(f"- {model}: {parts}; {d['after_diodes_v']:.2f} V after the diodes, before resistive losses.")
        add(f"- Resistive parts at R1max/shunt: {b['resistive_parts_v'] * 1e3:.0f} mV more, plus copper.")
        add('')
    add(f"### End-to-end screen, information only (2 oz, {results['inputs'][0]} input, M1)")
    add('')
    add('| Rail | Source min | Harness | Bus | Ribbon (equal shares) | Load end | Module min (assumed) | Margin |')
    add('| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |')
    for kind in results['inputs'][:1]:
        for rail, r in end_to_end(results, '2oz', kind, 'M1').items():
            add(f"| {rail} | {r['source_min_v']:.2f} | {fmt_mv(r['harness_v'])} mV | {fmt_mv(r['bus_v'])} mV | {fmt_mv(r['ribbon_v'])} mV | "
                f"{r['load_end_v']:.2f} | {r['module_min_v']:.2f} | {r['margin_v'] * 1000:+.0f} mV |")
    add('')
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--profile', default='base', choices=sorted(PROFILES))
    ap.add_argument('--board', help='board file; default from the profile, relative to the repository root')
    ap.add_argument('--cell', type=float, default=0.25, help='zone raster cell in mm (<= 0.25)')
    ap.add_argument('--no-refill', action='store_true', help='use stored zone fills instead of refilling')
    ap.add_argument('--json', help='write full results as JSON')
    args = ap.parse_args(argv)
    if args.cell > 0.25:
        ap.error('--cell must be <= 0.25 mm')
    results = run(args.profile, args.board, args.cell, not args.no_refill)
    print(markdown(results))
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1, default=float) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
