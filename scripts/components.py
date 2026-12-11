#!/usr/bin/env python3
"""Generate or verify component skills, pin maps and documentation from KiCad."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

def natural(value):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', value)]

def dump(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + '\n'

def footprint_id(fp):
    identifier = fp.GetFPID()
    return str(identifier.GetLibNickname()) + ':' + str(identifier.GetLibItemName())

def inventory():
    import pcbnew as pcb
    with tempfile.TemporaryDirectory(prefix='zudo-bus-components-') as temp:
        netfile = Path(temp) / 'board.xml'
        subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', str(netfile), str(ROOT / 'zudo-bus.kicad_sch')], check=True, capture_output=True)
        netlist = ET.parse(netfile)
    nets = collections.defaultdict(dict)
    for net in netlist.findall('.//nets/net'):
        for node in net.findall('node'):
            nets[node.get('ref')][node.get('pin')] = net.get('name')
    board = pcb.LoadBoard(str(ROOT / 'zudo-bus.kicad_pcb'))
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    assert len(footprints) == len(list(board.GetFootprints())), 'Duplicate PCB references'
    groups = collections.defaultdict(list)
    for comp in netlist.findall('.//components/comp'):
        ref = comp.get('ref')
        fields = {f.get('name'): f.text for f in comp.findall('./fields/field')}
        code = fields.get('LCSC Part')
        if ref.startswith('TP'):
            code = 'board-features'
        assert code, f'{ref}: missing purchasing ID'
        fp = footprints.pop(ref)
        assert fp.GetValue() == comp.findtext('value'), f'{ref}: value mismatch'
        assert footprint_id(fp) == comp.findtext('footprint'), f'{ref}: footprint mismatch'
        pads = []
        for pad in fp.Pads():
            number = pad.GetNumber()
            assert pad.GetNetname() == nets[ref].get(number), f'{ref}.{number}: net mismatch'
            pos = pad.GetPosition()
            pads.append({'pin': number, 'net': pad.GetNetname(), 'xy_mm': [round(pcb.ToMM(pos.x), 6), round(pcb.ToMM(pos.y), 6)], 'size_mm': [round(pcb.ToMM(pad.GetSize().x), 6), round(pcb.ToMM(pad.GetSize().y), 6)], 'drill_mm': round(pcb.ToMM(pad.GetDrillSize().x), 6)})
        groups[code].append({'reference': ref, 'value': comp.findtext('value'), 'symbol': comp.find('libsource').get('lib') + ':' + comp.find('libsource').get('part'), 'footprint': comp.findtext('footprint'), 'pins': dict(sorted(nets[ref].items(), key=lambda x: natural(x[0]))), 'pads': sorted(pads, key=lambda x: natural(x['pin']))})
    for ref, fp in footprints.items():
        assert fp.IsBoardOnly() and ref.startswith('H'), f'Unexpected extra footprint {ref}'
        groups['board-features'].append({'reference': ref, 'value': fp.GetValue(), 'footprint': footprint_id(fp), 'pins': {}, 'pads': []})
    for parts in groups.values():
        parts.sort(key=lambda x: natural(x['reference']))
    assert sum(len(v) for k,v in groups.items() if k != 'board-features') == 49
    assert len(groups['board-features']) == 14
    expected = ['-12V rail']*2 + ['GND']*6 + ['+12V rail']*2 + ['+5V rail']*2 + ['CV rail']*2 + ['GATE rail']*2
    for part in groups['C4749189']:
        assert [part['pins'][str(i)] for i in range(1,17)] == expected
        assert len(part['pads']) == 16
        assert all(abs(pad['drill_mm']-1.02)<1e-6 for pad in part['pads'])
    assert len(groups['C4749189']) == 8
    return groups

def outputs(groups):
    notes = json.loads((ROOT / 'components/review-notes.json').read_text())
    sources = json.loads((ROOT / 'components/sources.json').read_text())
    assert set(notes) == set(groups)-{'board-features'} == set(sources)
    output = {}
    bom = ['# Bill of Materials', '', 'Generated from the fitted schematic and PCB. Component research, exact pin maps and open checks are in the [component catalog](../components/catalog.md).', '', '**17 purchasing parts / 49 purchased placements**, plus four fabricated test pads and ten mounting holes. Hardware remains untested. Historical order snapshots are not manufacturing outputs for this revision.', '', '| LCSC | Manufacturer part | Quantity | References |', '| --- | --- | ---: | --- |']
    csv_stream = io.StringIO()
    writer = csv.writer(csv_stream, lineterminator='\n')
    writer.writerow(['LCSC Part','Manufacturer','MPN','Quantity','Designators','Footprint'])
    catalog = ['---', 'sidebar_position: 2', '---', '', '# Component catalog', '', 'Generated from the KiCad files and reviewed component records. Run `scripts/components.py --check` with KiCad\'s Python to detect drift. Datasheet review and design checks do not constitute tested hardware.', '', '49 purchased placements, 17 purchasing parts, four test pads and ten mounting holes.', '', '| Part | Manufacturer part | References |', '| --- | --- | --- |']
    for code in sorted(notes, key=natural):
        note, source = notes[code], sources[code]
        local = ROOT / source['local_path']
        assert hashlib.sha256(local.read_bytes()).hexdigest() == source['sha256'], f'{code}: source hash mismatch'
        assert max(note['pages']) <= source['page_count'], f'{code}: invalid source page'
        assert all(c in notes for c in note['related'])
        slug = 'component-' + code.lower()
        record = {'schema_version': 1, 'lcsc': code, 'manufacturer': source['manufacturer'], 'mpn': source['mpn'], 'role': note['role'], 'source': source, 'reviewed_page_locators': note['pages'], 'facts': note['facts'], 'design_decisions': note['decisions'], 'open_checks': note['open_checks'], 'related_parts': note['related'], 'hardware_tested': False, 'placements': groups[code]}
        skill = f'---\nname: {slug}\ndescription: Review {source["mpn"]} {code} in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.\n---\n\n# {source["mpn"]} ({code})\n\n{note["role"]}\n\nRead [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.\n\n'
        skill += '\n'.join('- '+s for s in note['decisions'])+'\n\nFor interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.\n'
        output[f'.claude/skills/{slug}/SKILL.md'] = skill
        output[f'.claude/skills/{slug}/record.json'] = dump(record)
        refs = ', '.join(x['reference'] for x in groups[code])
        bom.append(f'| [{code}](../components/records/{code.lower()}.md) | {source["mpn"]} | {len(groups[code])} | {refs} |')
        writer.writerow([code,source['manufacturer'],source['mpn'],len(groups[code]),refs,groups[code][0]['footprint']])
        catalog.append(f'| [{code}](records/{code.lower()}.md) | {source["mpn"]} | {refs} |')
        page = [f'# {source["mpn"]} ({code})', '', note['role'], '', f'Manufacturer: {source["manufacturer"]}. References: {refs}.', '', f'[Manufacturer datasheet]({source["url"]}) — reviewed PDF page locators: '+', '.join(map(str,note['pages']))+'. Local evidence and SHA-256 are recorded in the component skill.', '', f'[Supplier identity](https://jlcpcb.com/partdetail/{code}). Availability and pricing must be checked when ordering.', '', '## Verified component facts', '']
        page += ['- '+s for s in note['facts']]
        page += ['', '## Decisions for this board', ''] + ['- '+s for s in note['decisions']]
        page += ['', '## Open checks — hardware untested', ''] + ['- '+s for s in note['open_checks']]
        page += ['', '## Fitted pin map', '', '| Reference | Pin → net | Footprint |', '| --- | --- | --- |']
        for part in groups[code]:
            mapping = '; '.join(f'{pin} → {net}' for pin,net in part['pins'].items())
            page.append(f'| {part["reference"]} | {mapping} | `{part["footprint"]}` |')
        page += ['', 'Related parts: '+', '.join(f'[{c}]({c.lower()}.md)' for c in note['related'])+'.', '']
        output[f'doc/docs/components/records/{code.lower()}.md'] = '\n'.join(page)
    catalog += ['', 'See [integration findings](integration.md) for design limitations and bench acceptance checks.', '']
    output['doc/docs/components/catalog.md'] = '\n'.join(catalog)
    bom += ['', '## Assembly and additional items', '', '- J101–J108 use DEALON DW254P-2X8-L0 (C4749189), replacing C5383092 and the custom printed shrouds. JLCPCB lists wave-solder assembly; confirm the process against the manufacturer drawing before ordering.', '- P1/P2 screw terminals and P3–P6 FASTON tabs are through-hole parts. Agree the actual assembly service or hand-assembly scope with the vendor.', '- Cables, screws, standoffs and washers are not counted among fitted purchasing parts. Covered copper lies inside the M3 washer envelope at H2, H3 and H5–H9; use insulating washers there (see the mechanical review).', '- The repository CSV is a purchasing inventory, not a released JLCPCB manufacturing package. Re-export and review Gerbers, drill files, BOM and placement files after resolving the [integration findings](../components/integration.md).', '', '## Power path (r3)', '', 'Each rail runs input terminal → reverse-polarity MOSFET (Q1 AO4407A, Q2 AO4468, Q3 AO4409) → protected rail with TVS (D1, D3, D5) and 10 µF (C1, C3, C4). Overcurrent protection is the zudo-pd source (PD15 PTCs, PD20 latched OC); the bus PTCs of the r3 draft, F1–F3, were dropped because their resistance broke the 0.20 V drop budget and their 2 A hold could not act first. The local AMS1117 +5 V mode, JP1, F4, U1, C2 and the SM4007PL/SS14 diodes are removed. R1–R2 are 2.2 kohm 0805 (C17520); R3 stays 1 kohm (C25623). No board current rating is inferred from component nominal ratings.', '']
    output['doc/docs/overview/bom.md'] = '\n'.join(bom)
    output['components/bom.csv'] = csv_stream.getvalue()
    output['components/placements.json'] = dump(groups)
    output['.claude/skills/component-board-features/record.json'] = dump({'schema_version':1, 'placements':groups['board-features'], 'hardware_tested':False, 'open_checks':['Check M3 screw-head, washer and standoff clearance in the enclosure; scripts/check-mechanical.py covers the board-side envelopes.', 'TP1, TP2 and TP3 measure the protected +12 V, -12 V and +5 V rails after the MOSFETs; TP6 is GND. Measure delivered voltage at the nearest and farthest connector as well.', 'Use insulated probes; continuity and rail isolation must be checked before applying power.']})
    output['.claude/skills/component-board-features/SKILL.md'] = '---\nname: component-board-features\ndescription: Review zudo-bus PCB test points, mounting holes, probe access and mechanical-only BOM exclusions.\n---\n\n# Board features\n\nRead [record.json](record.json) for the six test pads and ten board-only mounting holes. These are fabricated PCB features, not LCSC purchases. TP1-TP3 measure the protected rails after the MOSFETs and TP6 is GND. Retain unique H1-H10 references and board_only / BOM exclusions on mounting holes. Check M3 hardware and probe access with the assembled enclosure. Run scripts/components.py --check after edits.\n'
    markdown = {name: text for name, text in output.items() if name.startswith('doc/') and name.endswith('.md')}
    formatter = "const prettier=require('prettier'); (async()=>{let data='';for await(const chunk of process.stdin){data+=chunk;}const input=JSON.parse(data); const result={}; for(const [name,text] of Object.entries(input)){const options=await prettier.resolveConfig(name.slice(4));result[name]=await prettier.format(text,{...options,filepath:name.slice(4)});} process.stdout.write(JSON.stringify(result));})().catch(e=>{console.error(e);process.exit(1);});"
    formatted = subprocess.run(['node', '-e', formatter], input=json.dumps(markdown), text=True, capture_output=True, cwd=ROOT/'doc')
    if formatted.returncode:
        raise RuntimeError(formatted.stderr)
    output.update(json.loads(formatted.stdout))
    return output

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write',action='store_true')
    mode.add_argument('--check',action='store_true')
    args=parser.parse_args()
    generated=outputs(inventory())
    stale=[]
    for name,text in generated.items():
        path=ROOT/name
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(text)
        elif not path.exists() or path.read_text()!=text:
            stale.append(name)
    if stale:raise SystemExit('Stale generated component artifacts:\n'+'\n'.join(stale))
    print(f'{"Generated" if args.write else "Verified"} {len(generated)} artifacts; 17 purchasing parts, 49 purchased placements, 14 board features; all fitted pins match the netlist.')

if __name__=='__main__':main()
