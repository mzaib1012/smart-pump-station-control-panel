#!/usr/bin/env python3
"""Generate the SPS-01 electrical drawing set (DXF, PDF, PNG) and CSV data files.
Usage:  python tools/build_drawings.py
"""
import csv, os, sys
from pathlib import Path
import ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment as TA

sys.path.insert(0, str(Path(__file__).parent))
from project_data import *

ROOT = Path(__file__).resolve().parent.parent
NSHEETS = len(SHEETS)

doc = ezdxf.new('R2018', setup=True)
doc.units = units.MM
msp = doc.modelspace()
for name, col in [('FRAME', 7), ('TEXT', 7), ('SYMBOL', 7), ('WIRE_L', 7), ('WIRE_N', 4), ('WIRE_PE', 3),
                  ('WIRE_DC', 5), ('WIRE_ETH', 30), ('WIRE_485', 6), ('TERMINAL', 6), ('JUNCTION', 5),
                  ('NOTES', 8), ('TABLE', 7), ('FIELD', 8)]:
    doc.layers.add(name, color=col)

OX = 0
def X(x): return OX + x

def T(s, x, y, h=2.2, layer='TEXT', rot=0, al=TA.LEFT):
    e = msp.add_text(str(s), height=h, rotation=rot, dxfattribs={'layer': layer})
    e.set_placement((X(x), y), align=al)

def W(pts, layer='WIRE_DC'):
    msp.add_lwpolyline([(X(a), b) for a, b in pts], dxfattribs={'layer': layer})

def L(a, b, layer='SYMBOL', **kw):
    msp.add_line((X(a[0]), a[1]), (X(b[0]), b[1]), dxfattribs={'layer': layer, **kw})

def R(x1, y1, x2, y2, layer='SYMBOL', **kw):
    msp.add_lwpolyline([(X(x1), y1), (X(x2), y1), (X(x2), y2), (X(x1), y2)], close=True,
                       dxfattribs={'layer': layer, **kw})

def C(x, y, r, layer='SYMBOL', **kw):
    msp.add_circle((X(x), y), r, dxfattribs={'layer': layer, **kw})

def J(x, y):
    h = msp.add_hatch(color=5, dxfattribs={'layer': 'JUNCTION'})
    h.paths.add_polyline_path([(X(x) - .9, y, 1), (X(x) + .9, y, 1)], is_closed=True)

def TERM(x, y, r=1.3):
    C(x, y, r, 'TERMINAL')

def ins(name, x, y):
    msp.add_blockref(name, (X(x), y))

def GND(x, y):
    L((x, y), (x, y - 3), 'WIRE_PE')
    for k, hw in enumerate([4, 2.6, 1.2]):
        L((x - hw, y - 3 - 1.6 * k), (x + hw, y - 3 - 1.6 * k), 'WIRE_PE')

# ---------------------------------------------------------------- blocks
A = {'layer': 'SYMBOL'}
def _no(b, act=None, cross=False, bar=False):
    b.add_line((0, 0), (0, -6), dxfattribs=A); b.add_line((0, -14), (0, -20), dxfattribs=A)
    b.add_line((0, -14), (-3.2, -6.5), dxfattribs=A)
    _act(b, act, cross, bar)

def _nc(b, act=None):
    b.add_line((0, 0), (0, -5), dxfattribs=A); b.add_line((0, -5), (-3.2, -5), dxfattribs=A)
    b.add_line((-3.2, -5), (-3.2, -6.5), dxfattribs=A)
    b.add_line((0, -14), (0, -20), dxfattribs=A); b.add_line((0, -14), (-3.2, -6.5), dxfattribs=A)
    _act(b, act)

def _act(b, act, cross=False, bar=False):
    d = {**A, 'linetype': 'DASHED'}
    if act:
        b.add_line((-1.6, -10.25), (-8, -10.25), dxfattribs=d)
        if act == 'push':
            b.add_line((-8, -8.25), (-8, -12.25), dxfattribs=A)
        elif act == 'sel':
            b.add_line((-8, -10.25), (-9.8, -8), dxfattribs=A); b.add_line((-8, -8.25), (-8, -12.25), dxfattribs=A)
        elif act == 'posn':
            b.add_circle((-9.2, -10.25), 1.2, dxfattribs=A)
        elif act == 'float':
            b.add_circle((-9.4, -10.25), 1.4, dxfattribs=A); b.add_line((-10.8, -10.25), (-8, -10.25), dxfattribs=A)
        elif act == 'therm':
            b.add_text('t', height=2.0, dxfattribs=A).set_placement((-12, -11.2), align=TA.LEFT)
            b.add_line((-8, -8.25), (-8, -12.25), dxfattribs=A)
    if cross:
        b.add_line((-1.2, -12.8), (1.2, -15.2), dxfattribs=A); b.add_line((-1.2, -15.2), (1.2, -12.8), dxfattribs=A)
    if bar:
        b.add_line((-1.8, -5.2), (1.8, -5.2), dxfattribs=A)

_no(doc.blocks.new('PB_NO'), 'push');   _nc(doc.blocks.new('PB_NC'), 'push')
_no(doc.blocks.new('CONTACT_NO'));      _nc(doc.blocks.new('CONTACT_NC'))
_no(doc.blocks.new('SEL_NO'), 'sel');   _no(doc.blocks.new('POSN_NO'), 'posn')
_nc(doc.blocks.new('THERMO_NC'), 'therm')
_nc(doc.blocks.new('FLOAT_NC'), 'float')
_no(doc.blocks.new('MCB'), cross=True); _no(doc.blocks.new('DISC'), bar=True, cross=True)
_no(doc.blocks.new('THERMO_NO'), 'therm')

b = doc.blocks.new('COIL')
b.add_line((0, 0), (0, -4), dxfattribs=A); b.add_lwpolyline([(-4, -4), (4, -4), (4, -14), (-4, -14)], close=True, dxfattribs=A)
b.add_line((0, -14), (0, -18), dxfattribs=A)
b.add_text('A1', height=1.8, dxfattribs=A).set_placement((-3.4, -7.5)); b.add_text('A2', height=1.8, dxfattribs=A).set_placement((-3.4, -12.5))
b = doc.blocks.new('DIODE')
b.add_line((0, 0), (0, -7), dxfattribs=A); b.add_line((0, -11), (0, -18), dxfattribs=A)
b.add_lwpolyline([(-2.5, -11), (2.5, -11), (0, -7)], close=True, dxfattribs=A); b.add_line((-2.5, -7), (2.5, -7), dxfattribs=A)
for nm, txt in [('LAMP', ''), ('HORN', 'HA')]:
    b = doc.blocks.new(nm)
    b.add_line((0, 0), (0, -4), dxfattribs=A); b.add_circle((0, -8), 4, dxfattribs=A); b.add_line((0, -12), (0, -16), dxfattribs=A)
    if nm == 'LAMP':
        b.add_line((-2.8, -5.2), (2.8, -10.8), dxfattribs=A); b.add_line((-2.8, -10.8), (2.8, -5.2), dxfattribs=A)
    else:
        b.add_text('HA', height=2.2, dxfattribs=A).set_placement((-2.2, -9.1))
b = doc.blocks.new('VALVE')
b.add_line((0, 0), (0, -4), dxfattribs=A); b.add_lwpolyline([(-4, -4), (4, -4), (4, -12), (-4, -12)], close=True, dxfattribs=A)
b.add_line((0, -12), (0, -16), dxfattribs=A); b.add_text('Y', height=2.5, dxfattribs=A).set_placement((-1, -9.3))

def frame(n):
    global OX
    OX = (n - 1) * 450
    R(0, 0, 420, 297, 'FRAME'); R(10, 10, 410, 287, 'FRAME')
    for k in range(8):                    # zone marks 1..8 / A..F
        for y in (10, 287):
            L((10 + 50 * k, y), (10 + 50 * k, y + (3 if y == 10 else -3)), 'FRAME')
            T(str(k + 1), 35 + 50 * k, 4.5 if y == 10 else 289.5, 2.5, al=TA.MIDDLE_CENTER)
    for k in range(6):
        for x in (10, 410):
            yy = 10 + k * 277 / 6
            L((x, yy), (x + (3 if x == 10 else -3), yy), 'FRAME')
            T('ABCDEF'[5 - k], 5 if x == 10 else 415, yy + 277 / 12, 2.5, al=TA.MIDDLE_CENTER)
    x0 = 210
    R(x0, 10, 410, 50, 'FRAME')
    for yy in (42, 34, 26, 18): L((x0, yy), (410, yy), 'FRAME')
    for xx in (x0 + 75, x0 + 135, x0 + 160): L((xx, 26), (xx, 34), 'FRAME')
    L((x0 + 100, 10), (x0 + 100, 18), 'FRAME'); L((x0 + 140, 10), (x0 + 140, 18), 'FRAME')
    T(PROJECT['title'] + '  (' + PROJECT['short'] + ')', x0 + 2, 44, 3.4)
    T(f'{n:02d}  ' + SHEETS[n - 1], x0 + 2, 36, 3.4)
    T('Drawn: ' + PROJECT['author'], x0 + 2, 28, 2.5); T('Date: ' + PROJECT['date'], x0 + 77, 28, 2.5)
    T('Rev: ' + PROJECT['rev'], x0 + 137, 28, 2.5); T('Doc: ' + PROJECT['docno'], x0 + 162, 28, 2.5)
    T('IEC 60204-1 | IEC 61082-1 | IEC 60617 | IEC 81346-2', x0 + 2, 20, 2.2)
    T(f'Sheet {n} / {NSHEETS}', x0 + 2, 12, 2.5); T('Format A3, scale 1:1', x0 + 102, 12, 2.3); T('Units: mm', x0 + 142, 12, 2.3)

def table(x0, ytop, widths, header, rows, rh=6.0, h=2.1, hh=2.3):
    n = len(rows) + 1; tw = sum(widths)
    for k in range(n + 1): L((x0, ytop - k * rh), (x0 + tw, ytop - k * rh), 'TABLE')
    cx = x0
    for w in widths + [0]:
        L((cx, ytop), (cx, ytop - n * rh), 'TABLE'); cx += w
    for r, row in enumerate([header] + rows):
        cx = x0
        for w, cell in zip(widths, row):
            T(cell, cx + 1.2, ytop - (r + 1) * rh + rh * 0.32, hh if r == 0 else h); cx += w

def notes(x, y, lines, h=2.3, dy=5.2):
    for k, s in enumerate(lines):
        T(s, x, y - dy * k, h + (0.6 if k == 0 else 0))

def box(x1, y1, x2, y2, lines=(), h=2.4):
    R(x1, y1, x2, y2)
    for k, s in enumerate(lines):
        T(s, x1 + 2, y2 - 5 - 5 * k, h + (0.6 if k == 0 else 0))

def addr_wire(i): return str(301 + i)

# ======================================================== SHEET 1 : COVER
frame(1)
T(PROJECT['title'].upper(), 25, 266, 7)
T('Electrical design package - Smart booster pump station, 2 x 5.5 kW variable-speed pumps', 25, 256, 3.3)
T('Duty/standby control, safe torque off, energy monitoring and IIoT-ready communication', 25, 249, 3.3)
T('Prepared by:  ' + PROJECT['author'], 25, 232, 4.2); T('Date:  ' + PROJECT['date_long'], 25, 224, 4.2)
T('Document no.:  ' + PROJECT['docno'], 25, 216, 4.2); T('Revision:  ' + PROJECT['rev'] + '  (first issue)', 25, 208, 4.2)
table(25, 196, [48, 90], ['Key data', 'Value'], [
    ['Supply', '400 V AC, 3~ + N + PE, 50 Hz (TN-S)'],
    ['Motors', '2 x 5.5 kW pumps with VFD, PTC protected'],
    ['Control voltage', '24 V DC (PELV), UPS-backed'],
    ['PLC I/O', '16 DI, 8 DO, 4 AI, 2 AO'],
    ['Safety', 'E-stop, STO, PL d target (Cat. 3)'],
    ['Comms', 'Ethernet, Modbus RTU, MQTT/OPC UA'],
    ['Enclosure', '1000 x 800 x 300 mm, IP54'],
    ['Standards', 'IEC 60204-1, 61439, 61800-5-2, 60617'],
], rh=6.4)
T('DRAWING INDEX', 190, 238, 3.2)
table(190, 234, [14, 160, 28], ['Sheet', 'Title', 'Rev'], [[f'{i + 1:02d}', s, 'A'] for i, s in enumerate(SHEETS)], rh=6.0)
T('REVISIONS', 25, 128, 3.2)
table(25, 124, [14, 28, 150, 36], ['Rev', 'Date', 'Description', 'By'], [['A', PROJECT['date_iso'], 'First issue for review', PROJECT['author']]], rh=6.0)
T('Design intent follows the listed standards; final compliance must be verified by the panel builder.', 25, 95, 2.4)
T('Terminal designations, ratings and part selections are vendor-neutral and must be confirmed against the chosen devices.', 25, 90, 2.4)

# ======================================================== SHEET 2 : NOTES / LEGEND
frame(2)
T('SYMBOL LEGEND (IEC 60617)', 25, 275, 3.4)
legend = [('PB_NO', 'Pushbutton, NO'), ('PB_NC', 'Pushbutton, NC'), ('SEL_NO', 'Selector, NO contact'), ('POSN_NO', 'Position switch, NO'),
          ('THERMO_NC', 'Thermostat, NC'), ('FLOAT_NC', 'Float switch, NC'), ('CONTACT_NO', 'Contact, NO'),
          ('CONTACT_NC', 'Contact, NC'), ('MCB', 'Circuit-breaker pole'), ('DISC', 'Switch-disconnector pole'),
          ('COIL', 'Relay coil'), ('DIODE', 'Flyback diode'), ('LAMP', 'Indicator lamp'), ('VALVE', 'Solenoid valve')]
for k, (blk, txt) in enumerate(legend):
    x = 40 + 55 * (k % 7); y = 262 if k < 7 else 225
    ins(blk, x, y); T(txt, x - 10, y - 25, 2.0)
TERM(40, 192); T('Terminal (-X)', 30, 186, 2.0); J(95, 192); T('Junction', 88, 186, 2.0)
W([(130, 192), (150, 192)], 'WIRE_L'); T('L1/L2/L3 black', 125, 186, 2.0)
W([(180, 192), (200, 192)], 'WIRE_N'); T('N light blue', 178, 186, 2.0)
W([(230, 192), (250, 192)], 'WIRE_PE'); T('PE green/yellow', 225, 186, 2.0)
W([(285, 192), (305, 192)], 'WIRE_DC'); T('24 V DC / signal blue', 275, 186, 2.0)
notes(25, 172, [
 'GENERAL NOTES',
 '1. Documentation per IEC 61082-1, symbols per IEC 60617, reference designations per IEC 81346-2:',
 '    -A device/assembly, -B sensor, -E fan, -F protective device, -G supply, -H signal, -K relay,',
 '    -M motor, -N network device, -PM meter, -Q switchgear, -S operator switch, -U converter,',
 '    -V diode, -W cable, -X terminal, -Y actuator.',
 '2. Conductor colours (IEC 60204-1 cl. 13.2): L1/L2/L3 black, N light blue, PE green-yellow,',
 '    DC control circuits blue. Minimum cross-section: 1.5 mm2 AC power, 0.75 mm2 24 V DC control.',
 '3. 24 V DC is PELV; 0 V is bonded to PE at one point only (IEC 60204-1 cl. 9.4.3.1).',
 '4. Power-circuit wire sizes per sheet 3 schedule; ferrules on all stranded conductors.',
 '5. Motor and analog cables shielded; motor-cable shield bonded 360 deg at both ends.',
 '6. All terminals and wires are marked with the numbers shown. Wire marker = wire number.',
 '7. Panel verification per IEC 60204-1 cl. 18 (continuity, insulation, functional test).',
 '8. Terminal names of the PLC/drive blocks are generic; map them to the chosen devices.',
], 2.2, 5.0)
T('WIRE NUMBERING', 215, 172, 3)
table(215, 167, [38, 150], ['Range', 'Circuit'], [
    ['100 - 108', 'Incoming 400 V (L1, L2, L3, N) before / after meter'],
    ['111-113 / 121-123', 'Drive feeders Q1 / Q2'],
    ['115-117 / 125-127', 'Motor cables M1 / M2 (U, V, W)'],
    ['131 / 132', '230 V feed to PSU G1 (L / N)'],
    ['200 / 201 / 210', '0 V / +24 V PSU / +24 V buffered'],
    ['211 - 215', 'Fused 24 V branches F1 - F5'],
    ['301 - 316', 'Digital inputs I0.0 - I1.7'],
    ['401 - 408', 'Digital output relay coils'],
    ['501 - 513', 'Relay contact outputs'],
    ['601 - 614', 'Analog inputs (signal / loop supply)'],
    ['701 - 712', 'Analog outputs (speed reference)'],
    ['801 - 806, 831-832', 'Safety circuit, STO channels'],
    ['901 - 903, 921-924', 'RS-485 bus, motor PTC'],
], rh=5.6)

# ======================================================== SHEET 3 : INCOMING POWER
frame(3)
T('SUPPLY 400 V AC, 3~ + N + PE, 50 Hz (TN-S)', 25, 279, 2.8)
for x, lab in [(20, 'X0:5 PE'), (30, 'X0:1 L1'), (40, 'X0:2 L2'), (50, 'X0:3 L3'), (60, 'X0:4 N')]:
    TERM(x, 272); T(lab, x - 4, 275, 1.9)
for x, lay, w in [(30, 'WIRE_L', 'L1'), (40, 'WIRE_L', 'L2'), (50, 'WIRE_L', 'L3'), (60, 'WIRE_N', 'N')]:
    W([(x, 270.7), (x, 258)], lay); ins('DISC', x, 258); W([(x, 238), (x, 225)], lay)
T('101' , 31.5, 231, 1.9); T('102', 41.5, 231, 1.9); T('103', 51.5, 231, 1.9); T('104', 61.5, 231, 1.9)
L((28.4, 247.75), (58.4, 247.75), linetype='DASHED')
T('-Q0', 70, 255, 2.5); T('Main switch-disconnector 3P+N, 40 A', 70, 250, 2.1)
T('door-coupled handle, lockable (IEC 60204-1 cl. 5.3)', 70, 245.5, 2.1)
W([(20, 270.7), (20, 75)], 'WIRE_PE'); T('PE', 22, 240, 2.0)
box(22, 195, 68, 225); T('-PM1', 24, 219.5, 2.4); T('Energy meter', 24, 215, 1.9); T('3P+N 65 A', 24, 211.5, 1.9)
for x, t in [(30, 'L1'), (40, 'L2'), (50, 'L3'), (60, 'N')]:
    TERM(x, 225, 1.0); TERM(x, 195, 1.0); T(t, x - 1.5, 221, 1.7); T(t, x - 1.5, 197, 1.7)
for x, t, yy in [(68, 'A', 214), (68, 'B', 206)]:
    TERM(x, yy, 1.0); T(t, x - 4, yy - 0.8, 1.7)
W([(69.3, 214), (85, 214)]); W([(69.3, 206), (85, 206)]); T('901/902 -> Sh.10 (RS-485)', 87, 209, 2.0)
rails = [(30, 185, 'WIRE_L', 'L1', '105'), (40, 179, 'WIRE_L', 'L2', '106'), (50, 173, 'WIRE_L', 'L3', '107'), (60, 167, 'WIRE_N', 'N', '108')]
for x, y, lay, nm, wn in rails:
    W([(x, 195), (x, y)], lay); W([(x, y), (395, y)], lay); J(x, y); T(f'{nm} ({wn})', 372, y + 1, 1.8)
# feeders
def feeder3(x, num, drv, wires):
    for k, (xx, ry) in enumerate([(x, 185), (x + 8, 179), (x + 16, 173)]):
        W([(xx, ry), (xx, 160)], 'WIRE_L'); J(xx, ry); ins('MCB', xx, 160); W([(xx, 140), (xx, 110)], 'WIRE_L')
        T(wires[k], xx + 1.2, 125, 1.8)
    L((x - 1.6, 149.75), (x + 14.4, 149.75), linetype='DASHED')
    T(f'-{num}', x + 20, 155, 2.4); T('MCB 3P C16 A', x + 20, 150.5, 1.9); T('10 kA', x + 20, 146.5, 1.9)
    T(f'-> Sh.4 (-{drv})', x - 2, 104, 2.0)
feeder3(100, 'Q1', 'U1', ['111', '112', '113']); feeder3(150, 'Q2', 'U2', ['121', '122', '123'])
# SPD
for k, (xx, ry, lay) in enumerate([(205, 185, 'WIRE_L'), (213, 179, 'WIRE_L'), (221, 173, 'WIRE_L'), (229, 167, 'WIRE_N')]):
    W([(xx, ry), (xx, 160)], lay); J(xx, ry); ins('MCB', xx, 160); W([(xx, 140), (xx, 128)], lay)
L((203.4, 149.75), (227.4, 149.75), linetype='DASHED')
T('-Q6', 234, 155, 2.4); T('MCB 4P C20 A', 234, 150.5, 1.9); T('(SPD back-up)', 234, 146.5, 1.9)
R(200, 108, 236, 128); T('-F0 SPD type 2', 201.5, 120, 2.0); T('3P+N, TN-S', 201.5, 115, 1.8)
W([(218, 108), (218, 75)], 'WIRE_PE'); J(218, 75)
TERM(236, 118, 1.0); TERM(236, 112, 1.0); T('aux contact -> I1.4 (Sh.7)', 200, 100, 1.9)
# single-phase feeders
def feeder2(x, num, lab1, lab2):
    W([(x, 185), (x, 160)], 'WIRE_L'); J(x, 185); W([(x + 10, 167), (x + 10, 160)], 'WIRE_N'); J(x + 10, 167)
    ins('MCB', x, 160); ins('MCB', x + 10, 160)
    L((x - 1.6, 149.75), (x + 8.4, 149.75), linetype='DASHED')
    T(f'-{num}', x + 14, 155, 2.4); T(lab1, x + 14, 150.5, 1.9); T(lab2, x + 14, 146.5, 1.9)
feeder2(262, 'Q3', 'MCB 1P+N C6 A', '24 V PSU feed')
W([(262, 140), (262, 110)], 'WIRE_L'); W([(272, 140), (272, 110)], 'WIRE_N'); T('131', 263, 125, 1.8); T('132', 273, 125, 1.8); T('-> Sh.5 (-G1)', 258, 104, 2.0)
feeder2(312, 'Q4', 'RCBO 1P+N B10', '30 mA, socket')
W([(312, 140), (312, 110)], 'WIRE_L'); W([(322, 140), (322, 110)], 'WIRE_N'); T('141', 313, 125, 1.8); T('142', 323, 125, 1.8)
R(308, 93, 326, 110); T('-XS1', 309, 103, 2.0); T('230 V', 309, 97, 1.8); W([(317, 93), (317, 75)], 'WIRE_PE'); J(317, 75)
feeder2(360, 'Q5', 'MCB 1P+N C2', 'fan -E1')
W([(360, 140), (360, 135)], 'WIRE_L'); ins('THERMO_NO', 360, 135); W([(360, 115), (360, 108), (364, 108), (364, 98)], 'WIRE_L')
W([(370, 140), (370, 110), (368, 110), (368, 98)], 'WIRE_N'); C(366, 92, 6); T('M', 364.5, 90.5, 2.4); T('1~', 364, 86.5, 1.7)
T('-B6', 342, 131, 2.0); T('-E1 fan 230 V', 372, 90, 1.9)
W([(20, 75), (395, 75)], 'WIRE_PE'); T('PE bar (-X0:5)', 22, 77, 2.0)
notes(24, 160, ['NOTES', 'Prospective short-circuit', 'current at X0 assumed', '<= 10 kA (verify on site).', 'Meter -PM1 measures', 'total station energy.', 'Single-phase loads on L1;', 'imbalance negligible.'], 2.0, 4.6)
T('PROTECTION AND CABLE SCHEDULE', 22, 71, 2.6)
table(22, 69, [14, 52, 18, 52, 40], ['Ref', 'Device', 'Rating', 'Protects', 'Cable (Cu)'], [
    ['-Q0', 'Switch-disconnector 3P+N', '40 A', 'Incoming supply', '5G10 mm2'],
    ['-Q6', 'MCB 4P C, 10 kA', '20 A', 'SPD -F0', '5G6 mm2'],
    ['-Q1/-Q2', 'MCB 3P C, 10 kA', '16 A', 'Drive U1 / U2', '4G2.5 mm2'],
    ['-Q3', 'MCB 1P+N C, 10 kA', '6 A', 'PSU -G1', '3G1.5 mm2'],
    ['-Q4', 'RCBO 1P+N B, 30 mA', '10 A', 'Socket XS1', '3G1.5 mm2'],
    ['-Q5', 'MCB 1P+N C', '2 A', 'Fan -E1', '3G1.5 mm2'],
], rh=5.0, h=1.9, hh=2.0)

# ======================================================== SHEET 4 : DRIVES
frame(4)
for d, x0 in enumerate([15, 220]):
    u = f'U{d + 1}'; m = f'M{d + 1}'; q = f'Q{d + 1}'
    wins = ['111', '112', '113'] if d == 0 else ['121', '122', '123']
    wout = ['115', '116', '117'] if d == 0 else ['125', '126', '127']
    T(f'DRIVE {d + 1}  -{u} / -{m}', x0, 281, 3.0)
    T(f'from -{q} (Sh.3)', x0 + 55, 273, 2.0)
    for k, dx in enumerate([25, 35, 45]):
        W([(x0 + dx, 272), (x0 + dx, 216.3)], 'WIRE_L'); T(wins[k], x0 + dx + 1.2, 245, 1.9); TERM(x0 + dx, 215, 1.0)
    W([(x0 + 55, 272), (x0 + 55, 216.3)], 'WIRE_PE'); TERM(x0 + 55, 215, 1.0); T('PE', x0 + 56.2, 245, 1.9)
    R(x0 + 8, 115, x0 + 140, 215)
    T(f'-{u}  VFD 5.5 kW, 400 V 3~', x0 + 62, 200, 2.4); T('EMC filter, STO, Modbus RTU', x0 + 62, 195, 1.9); T('PTC input, relay output', x0 + 62, 190.5, 1.9)
    for dx, t in [(25, 'L1'), (35, 'L2'), (45, 'L3'), (55, 'PE')]:
        T(t, x0 + dx - 1.5, 209, 1.8); T({'L1': 'U', 'L2': 'V', 'L3': 'W', 'PE': 'PE'}[t], x0 + dx - 1.5, 118, 1.8)
    for dx in [25, 35, 45, 55]: TERM(x0 + dx, 115, 1.0)
    # motor feeder with X4 terminals
    base = 1 if d == 0 else 7
    L((x0 + 17, 112), (x0 + 63, 112)); 
    R(x0 + 17, 78, x0 + 63, 112, 'FIELD', linetype='DASHED')
    T(f'-W{d + 1}1 shielded', x0 + 18.5, 106, 1.6); T('4G2.5 mm2', x0 + 18.5, 102.5, 1.6)
    for k, dx in enumerate([25, 35, 45]):
        W([(x0 + dx, 113.7), (x0 + dx, 96.3)], 'WIRE_L'); TERM(x0 + dx, 95, 1.0); T(f'X4:{base + k}', x0 + dx + 1.2, 96.5, 1.6)
        W([(x0 + dx, 93.7), (x0 + dx, 76)], 'WIRE_L'); T(wout[k], x0 + dx + 1.2, 85, 1.8)
    W([(x0 + 55, 113.7), (x0 + 55, 96.3)], 'WIRE_PE'); TERM(x0 + 55, 95, 1.0); T(f'X4:{base + 3}', x0 + 56.2, 96.5, 1.6)
    W([(x0 + 55, 93.7), (x0 + 55, 73), (x0 + 50, 73)], 'WIRE_PE')
    R(x0 + 20, 70, x0 + 50, 76); T('U1', x0 + 24, 71.7, 1.6); T('V1', x0 + 34, 71.7, 1.6); T('W1', x0 + 44, 71.7, 1.6)
    C(x0 + 35, 62, 8); T('M', x0 + 32.8, 60.5, 3); T('3~', x0 + 32, 55.5, 2)
    T(f'-{m} Pump {d + 1} motor', x0 + 46, 62, 2.0); T('5.5 kW, 400 V, 11.2 A', x0 + 46, 57.5, 1.8)
    # PTC
    for k, dx in enumerate([105, 115]):
        W([(x0 + dx, 113.7), (x0 + dx, 96.3)]); TERM(x0 + dx, 95, 1.0); W([(x0 + dx, 93.7), (x0 + dx, 76)])
        T(f'X4:{base + 4 + k}', x0 + dx + 1.2, 96.5, 1.6); T(f'92{2 * d + 1 + k}', x0 + dx + 1.2, 84, 1.8)
        T(f'PTC{k + 1}', x0 + dx - 3, 118, 1.7); TERM(x0 + dx, 115, 1.0)
    R(x0 + 98, 63, x0 + 122, 76); T(f'PTC -{m}', x0 + 100, 67, 1.9)
    # control terminals
    ctl = [('STO1', '831', '>Sh6 K10:13', 'WIRE_DC'), ('STO2', '832', '>Sh6 K10:23', 'WIRE_DC'), ('SC', '200', '0 V', 'WIRE_DC'),
           ('DI1', '501' if d == 0 else '502', f'>Sh8 K{d + 1}:14', 'WIRE_DC'), ('DI3', '503' if d == 0 else '513', '>Sh8 K3', 'WIRE_DC'),
           ('+24V', '521,523' if d == 0 else '522,524', '>Sh8 K1/K3' if d == 0 else '>Sh8 K2/K3', 'WIRE_DC'),
           ('AI1', '701' if d == 0 else '711', '>Sh9 A2:AO' + str(d), 'WIRE_DC'), ('AGND', '702' if d == 0 else '712', '>Sh9 A2:AO' + str(d) + '-', 'WIRE_DC'),
           ('R1A', '211', '>Sh5 F1', 'WIRE_DC'), ('R1C', '308' if d == 0 else '309', '>Sh7 I0.' + ('7' if d == 0 else '8'), 'WIRE_DC'),
           ('485A', '901', '>Sh10', 'WIRE_485'), ('485B', '902', '>Sh10', 'WIRE_485'), ('SG', '903', '>Sh10', 'WIRE_485')]
    ctl[9] = ('R1C', '308' if d == 0 else '309', '>Sh7 ' + ('I0.7' if d == 0 else 'I1.0'), 'WIRE_DC')
    for k, (nm, wn, dest, lay) in enumerate(ctl):
        y = 208 - 6 * k
        TERM(x0 + 140, y, 1.0); T(nm, x0 + 118, y - 0.8, 1.8)
        W([(x0 + 141.3, y), (x0 + 151, y)], lay); T(wn, x0 + 142, y + 0.9, 1.5); T(dest, x0 + 152, y - 0.8, 1.6)

# ======================================================== SHEET 5 : 24 V DC
frame(5)
T('from -Q3 (Sh.3)', 28, 281, 2.0)
W([(35, 276), (35, 256.3)], 'WIRE_L'); T('131', 36.5, 265, 1.9); W([(50, 276), (50, 256.3)], 'WIRE_N'); T('132', 51.5, 265, 1.9)
W([(65, 262), (65, 256.3)], 'WIRE_PE'); GND(65, 262)
box(25, 215, 95, 255); T('-G1', 28, 246, 2.6); T('PSU 230 V AC / 24 V DC, 10 A', 28, 241, 2.0)
for x, t in [(35, 'L'), (50, 'N'), (65, 'PE')]: TERM(x, 255, 1.0); T(t, x - 1, 250, 1.8)
TERM(40, 215, 1.0); TERM(80, 215, 1.0); T('+', 39, 219, 2); T('-', 79.5, 219, 2)
TERM(95, 240, 1.0); TERM(95, 233, 1.0); T('13', 88, 239.2, 1.6); T('14', 88, 232.2, 1.6)
W([(96.3, 240), (108, 240)]); W([(96.3, 233), (108, 233)]); T('DC-OK -> I1.5 (Sh.7)', 110, 235, 2.0)
W([(40, 213.7), (40, 196)]); T('201', 41.5, 205, 1.8); W([(80, 213.7), (80, 196)]); T('200', 81.5, 205, 1.8)
box(25, 150, 115, 195); T('-G2', 28, 186, 2.6); T('DC-UPS 24 V / 10 A', 28, 181, 2.0); T('+ battery management', 28, 176.5, 1.8)
TERM(40, 195, 1.0); TERM(80, 195, 1.0); T('IN+', 36, 189, 1.6); T('IN-', 76, 189, 1.6)
TERM(60, 150, 1.0); TERM(80, 150, 1.0); T('OUT+', 55, 154, 1.6); T('OUT-', 75, 154, 1.6)
TERM(115, 190, 1.0); TERM(115, 180, 1.0); T('B+', 108, 189.2, 1.6); T('B-', 108, 179.2, 1.6)
R(140, 175, 185, 195); T('-BAT1', 143, 187, 2.2); T('24 V / 7 Ah (2x12 V)', 143, 181, 1.8)
W([(116.3, 190), (140, 190)]); W([(116.3, 180), (140, 180)]); T('+', 130, 191.5, 2); T('-', 130, 181.5, 2)
TERM(115, 168, 1.0); TERM(115, 161, 1.0); T('13', 108, 167.2, 1.6); T('14', 108, 160.2, 1.6)
W([(116.3, 168), (128, 168)]); W([(116.3, 161), (128, 161)]); T('mains OK -> I1.6 (Sh.7)', 130, 163, 2.0)
W([(60, 148.7), (60, 135), (395, 135)]); W([(80, 148.7), (80, 145), (395, 145)]); J(60, 135); J(80, 145)
T('+24 V (210) buffered', 280, 137, 2.1); T('0 V (200)', 280, 147, 2.1)
for k, (f, (amp, wn, desc)) in enumerate(FUSES.items()):
    x = 150 + 55 * k
    W([(x, 135), (x, 135)]); J(x, 135); ins('MCB', x, 135); W([(x, 115), (x, 98)])
    T(f'-{f}', x + 3, 128, 2.3); T(amp, x + 3, 123.5, 1.9); T(wn, x + 1.2, 106, 1.9)
    T(desc, x - 14, 92, 1.6); T('-> Sh.' + {'F1': '7, 9', 'F2': '9', 'F3': '8', 'F4': '6', 'F5': '10'}[f], x - 14, 88, 1.6)
notes(25, 130, ['NOTES', 'Branches protected by electronic DC', 'circuit protectors or DC-rated MCBs.', 'Verify PSU short-circuit current trips', 'each protector (selectivity).', 'PSU and UPS sized for 2x load.'], 2.0, 4.6)
T('24 V DC LOAD BUDGET', 215, 272, 2.8)
rows = [[n, b, f'{a:.2f}'] for n, b, a in LOADS]
tot = sum(a for _, _, a in LOADS)
rows += [['Subtotal (all branches)', '', f'{tot:.2f}'], ['UPS battery charging (max.)', '', f'{UPS_CHARGE_A:.2f}'],
         ['Total vs. 10 A PSU rating', '', f'{tot + UPS_CHARGE_A:.2f}  ({(tot + UPS_CHARGE_A) / 10 * 100:.0f} %)']]
table(215, 269, [120, 18, 50], ['Load', 'Branch', 'Current (A)'], rows, rh=5.6)

# ======================================================== SHEET 6 : SAFETY
frame(6)
W([(22, 270), (290, 270)]); T('+24 V (214) from -F4 (Sh.5)', 24, 272, 2.1)
W([(22, 60), (290, 60)]); T('0 V (200)', 24, 62, 2.1)
box(125, 140, 275, 225); T('-K10  Safety relay, 2 channels', 130, 212, 2.6); T('Cat. 3 / PL d, manual monitored reset', 130, 206, 2.0); T('2 safe NO + 1 aux NO', 130, 201, 2.0)
for x, t in [(130, 'A1'), (150, 'S11'), (170, 'S12'), (190, 'S22'), (210, 'S21'), (235, 'S33'), (260, 'S34')]:
    TERM(x, 225, 1.0); T(t, x - 3, 219, 1.8)
TERM(265, 140, 1.0); T('A2', 262, 144, 1.8)
W([(130, 270), (130, 226.3)]); J(130, 270); W([(265, 138.7), (265, 60)]); J(265, 60)
# channel 1
W([(150, 226.3), (150, 250), (160, 250)], 'WIRE_DC'); ins('CONTACT_NC', 160, 250); W([(160, 230), (170, 230), (170, 226.3)], 'WIRE_DC')
W([(210, 226.3), (210, 250), (200, 250)], 'WIRE_DC'); ins('CONTACT_NC', 200, 250); W([(200, 230), (190, 230), (190, 226.3)], 'WIRE_DC')
L((158.4, 239.75), (198.4, 239.75), linetype='DASHED'); C(178.4, 239.75, 3.2); L((175.9, 237.9), (180.9, 241.6)); 
T('-S0 EMERGENCY STOP', 150, 258, 2.4); T('2 NC, dual channel', 156, 253, 1.9)
for x, y, t in [(150, 243, 'X6:1'), (165, 230, 'X6:2'), (210, 243, 'X6:3'), (195, 230, 'X6:4')]:
    TERM(x, y, 1.0)
T('X6:1', 143, 244, 1.6); T('X6:2', 160, 232.2, 1.6); T('X6:3', 211.5, 244, 1.6); T('X6:4', 191, 232.2, 1.6)
T('801', 143, 236, 1.7); T('802', 171.5, 228, 1.7); T('803', 211.5, 236, 1.7); T('804', 185, 227.7, 1.7)
# reset
W([(235, 226.3), (235, 250), (248, 250)]); ins('PB_NO', 248, 250); W([(248, 230), (260, 230), (260, 226.3)])
TERM(235, 243, 1.0); TERM(254, 230, 1.0); T('X6:5', 228, 244, 1.6); T('X6:6', 250, 232.2, 1.6); T('805', 236.5, 236, 1.7); T('806', 262, 228, 1.7)
T('-S2 RESET', 241, 258, 2.2); T('(blue, NO)', 243, 253, 1.9)
# outputs
W([(105, 270), (105, 125), (215, 125)]); J(105, 270); T('+24 V (214) safe feed', 108, 127, 1.9)
for x, nm, w in [(160, '13/14', '831'), (200, '23/24', '832')]:
    J(x, 125); ins('CONTACT_NO', x, 125); W([(x, 105), (x, 80)]); T(f'-K10:{nm}', x + 3, 118, 2.0); T(w, x + 1.5, 92, 1.9)
T('STO1 of -U1 and -U2 (Sh.4)', 122, 74, 2.0); T('STO2 of -U1 and -U2 (Sh.4)', 182, 74, 2.0)
T('SAFETY FUNCTION SF1', 292, 266, 2.8)
notes(292, 259, ['Trigger: emergency stop -S0 (2 NC)', 'Action: -K10 opens both safe contacts,', '  drives -U1/-U2 reach safe torque off', '  (STO) on both channels.', 'Stop category 0 (IEC 60204-1 cl. 9.2.2).', 'Reset: manual, via -S2 (monitored).', 'Feedback: -K10:33/34 -> PLC I0.0.', 'Target: PL d, Cat. 3 (ISO 13849-1).', 'Verification: calculate PFHd with', '  device data (not part of this package).', 'E-stop is hard-wired: PLC and network', '  cannot override the safe state.'], 2.0, 4.8)

# ======================================================== SHEET 7 : DIGITAL INPUTS
frame(7)
W([(22, 268), (395, 268)]); T('+24 V (211) from -F1 (Sh.5)', 24, 270.5, 2.1)
R(28, 105, 395, 165)
for i, (addr, tag, dev, blk, sd, ld, term) in enumerate(DI):
    x = 36 + 23.5 * i
    J(x, 268)
    if term:
        W([(x, 268), (x, 259.3)]); TERM(x, 258, 1.0); T(f'X1:{2 * sum(1 for d in DI[:i] if d[6]) + 1}', x + 1.5, 259.5, 1.6); W([(x, 256.7), (x, 250)])
    else:
        W([(x, 268), (x, 250)])
    ins(blk, x, 250); T(dev, x + 1.5, 244.5, 1.7)
    if term:
        W([(x, 230), (x, 216.3)]); TERM(x, 215, 1.0); T(f'X1:{2 * sum(1 for d in DI[:i] if d[6]) + 2}', x + 1.5, 210, 1.6); W([(x, 213.7), (x, 166.3)])
    else:
        W([(x, 230), (x, 166.3)])
    T(addr_wire(i), x + 1.5, 224, 1.8)
    TERM(x, 165, 1.0); T(addr, x - 3.2, 157, 2.2)
    T(sd, x + 3.2, 168, 1.9, rot=90)
T('-A1  PLC CPU 24 V DC, 16 DI / 8 DO', 40, 140, 3.2); T('Digital inputs: 24 V DC, sinking type, group common 1M tied to 0 V, field contacts switch +24 V', 40, 132, 2.2)
for x, lab in [(50, 'L+'), (70, 'M'), (90, '1M')]:
    TERM(x, 105, 1.0); T(lab, x - 2, 109, 2.1)
W([(50, 103.7), (50, 88), (22, 88), (22, 268)]); T('211', 24, 92, 1.8); J(22, 268)
W([(70, 103.7), (70, 65)]); W([(90, 103.7), (90, 65)]); W([(60, 65), (125, 65)]); J(70, 65); J(90, 65); T('100', 72, 80, 1.8); T('100', 92, 80, 1.8)
T('0 V (200)', 128, 64, 2.1)
notes(140, 97, ['NOTES', '1. Terminal circles on the field/door side = interface strip -X1; devices without terminal are', '    wired directly inside the cabinet.', '2. Stop -S6, level floats -B7/-B8, thermostat -B5 and supervision contacts are wired fail-safe', '    (closed = healthy), so a broken wire is detected as a fault.', '3. Signal wiring 0.75 mm2 blue, routed apart from power wiring (IEC 60204-1 cl. 13.5).'], 2.0, 4.8)

# ======================================================== SHEET 8 : DIGITAL OUTPUTS
frame(8)
R(25, 225, 382, 265); T('-A1  PLC CPU 24 V DC, 16 DI / 8 DO - digital outputs (24 V DC, sourcing, 0.5 A)', 100, 252, 3.0); T('(same device as sheet 7; output group supplied via 2L+ / 2M)', 100, 245, 2.1)
TERM(50, 265, 1.0); TERM(70, 265, 1.0); T('L+', 48, 259, 2.0); T('2L+', 66, 259, 2.0)
W([(50, 266.3), (50, 278), (36, 278)]); T('+24 V (211), see Sh.7', 36, 280, 2.0)
W([(70, 266.3), (70, 272), (388, 272), (388, 150), (170, 150)]); T('+24 V (213) from -F3 (Sh.5)', 200, 274, 2.1)
W([(25, 165), (380, 165)]); T('0 V (200)', 27, 167, 2.0)
for x, lab in [(361, 'M'), (372, '2M')]:
    TERM(x, 225, 1.0); T(lab, x - 2, 229, 2.0); W([(x, 223.7), (x, 165)]); J(x, 165)
kk = 0
for i, (addr, tag, rel, kind, load, desc) in enumerate(DO):
    x = 30 + 44 * i; xc = x + 24
    TERM(x, 225, 1.0); T(addr, x - 4, 229, 2.1)
    W([(x, 223.7), (x, 205)]); T(str(401 + i), x + 2, 214, 1.8); J(x, 210); W([(x, 210), (x + 9, 210)])
    ins('COIL', x, 205); ins('DIODE', x + 9, 210); T(f'-V{i + 1}', x + 12, 197, 1.8)
    W([(x + 9, 192), (x + 9, 182), (x, 182)]); J(x, 182); W([(x, 187), (x, 165)]); J(x, 165)
    T(rel, x - 14, 196, 2.3)
    if kind in ('vfd', 'vfd2'):
        TERM(xc, 158, 1.0); W([(xc, 156.7), (xc, 150)]); ins('CONTACT_NO', xc, 150)
        u = 'U1' if i != 1 else 'U2'
        T(f'-{u}:+24V', xc - 6, 161, 1.7); T('52' + str(1 + (i if i < 2 else 2)), xc + 1.5, 153, 1.7)
        W([(xc, 130), (xc, 118.3)]); TERM(xc, 117, 1.0); T(str(501 + i), xc + 1.5, 124, 1.8)
        T(f'{load if kind == "vfd" else "-U1:DI3"}', xc - 6, 111, 1.8)
        T(f'{rel}:13/14', xc + 2 if kind == 'vfd' else xc - 22, 140, 1.8)
        if kind == 'vfd2':
            xc2 = x + 36
            TERM(xc2, 158, 1.0); W([(xc2, 156.7), (xc2, 150)]); ins('CONTACT_NO', xc2, 150); T('-U2:+24V', xc2 - 4, 161, 1.7); T('524', xc2 + 1.5, 153, 1.7)
            W([(xc2, 130), (xc2, 118.3)]); TERM(xc2, 117, 1.0); T('513', xc2 + 1.5, 124, 1.8); T('-U2:DI3', xc2 - 4, 111, 1.8); T(f'{rel}:23/24', xc2 + 2, 140, 1.8)
    else:
        J(xc, 150); W([(xc, 150), (xc, 150)]); ins('CONTACT_NO', xc, 150); T(f'{rel}:13/14', xc + 2, 140, 1.8)
        W([(xc, 130), (xc, 119.3)]); TERM(xc, 118, 1.0); T(str(501 + i), xc + 1.5, 124, 1.8)
        kk += 1; T(f'X2:{kk}', xc + 1.5, 113, 1.6)
        W([(xc, 116.7), (xc, 105)])
        if kind in ('LAMP', 'HORN', 'VALVE'):
            ins(kind, xc, 105); W([(xc, 89), (xc, 80.3)])
            T(load, xc + 5, 98, 2.0); T({'-Y1': 'Inlet valve', '-H1': 'Green: running', '-H2': 'Red: alarm', '-H3': 'Horn'}[load], xc + 5, 94, 1.7)
        else:
            T('SPARE (future)', xc + 3, 98, 2.0); W([(xc, 105), (xc, 80.3)], 'WIRE_DC')
        TERM(xc, 79, 1.0); T(f'X2:{kk + 5}', xc + 1.5, 73.5, 1.6); W([(xc, 77.7), (xc, 70)]); J(xc, 70)
W([(160, 150), (388, 150)]); 
for i in range(3, 8): J(30 + 44 * i + 24, 150)
W([(170, 70), (380, 70)]); T('0 V (200) field return via -X2:6..10', 172, 66, 2.0)
notes(28, 100, ['NOTES', '1. Each PLC output drives one', '    interposing relay (-K1..-K8).', '2. Flyback diode -V across each', '    coil protects the PLC output.', '3. -K1..-K3 switch the 24 V', '    supplied by the drives', '    themselves (own potential).', '4. -K3 has 2 NO contacts: reset', '    for -U1 and -U2 separately.', '5. K4..K8: loads on rail 213.'], 2.0, 4.8)

# ======================================================== SHEET 9 : ANALOG
frame(9)
W([(25, 268), (255, 268)]); T('+24 V (212) analog loop supply from -F2 (Sh.5)', 27, 270.5, 2.1)
R(30, 120, 250, 185); T('-A2  Analog I/O module', 100, 170, 3.0); T('4 AI (4-20 mA), 2 AO (0-10 V)', 100, 164, 2.1)
for k, (ch, tag, dev, desc, rng, eng) in enumerate(AI):
    x = 55 + 55 * k
    J(x, 268); W([(x, 268), (x, 258.3)]); TERM(x, 257, 1.0); T(f'X3:{3 * k + 1}', x + 1.5, 259, 1.6); W([(x, 255.7), (x, 239)]); T(str(611 + k), x + 1.5, 248, 1.8)
    C(x, 232, 7); T('mA', x - 2.2, 231, 2.0); T('+', x + 1, 238.5, 1.8); T('-', x + 1, 224, 1.8)
    W([(x, 225), (x, 206.3)]); TERM(x, 205, 1.0); T(f'X3:{3 * k + 2}', x + 1.5, 207, 1.6); W([(x, 203.7), (x, 186.3)]); T(str(601 + k), x + 1.5, 195, 1.8)
    TERM(x, 185, 1.0); T(ch + '+', x - 3, 178, 1.9)
    L((x - 12, 262), (x - 12, 224), 'WIRE_PE', linetype='DASHED'); TERM(x - 12, 222, 1.0); T(f'X3:{3 * k + 3}', x - 21, 223.2, 1.6); GND(x - 12, 220)
    T(f'{dev} {ch}', x + 9, 238, 1.8); T({'-B1': 'Tank level', '-B2': 'Discharge press.', '-B3': 'Suction press.', '-B9': 'Flow meter'}[dev], x + 9, 234, 1.6); T(eng, x + 9, 230, 1.6)
T('shield: PE at cabinet end only', 30, 252, 1.7, rot=0)
for k, (xp, xm, wp, wm, tgt) in enumerate([(60, 75, '701', '702', 'U1'), (140, 155, '711', '712', 'U2')]):
    TERM(xp, 120, 1.0); TERM(xm, 120, 1.0); T(f'AO{k}+', xp - 3, 124, 1.8); T(f'AO{k}-', xm - 3, 124, 1.8)
    W([(xp, 118.7), (xp, 92)]); W([(xm, 118.7), (xm, 92)]); T(wp, xp + 1.2, 105, 1.8); T(wm, xm + 1.2, 105, 1.8)
    R(xp - 4, 94, xm + 4, 114, 'FIELD', linetype='DASHED'); T(f'-> -{tgt}:AI1 / AGND (Sh.4)', xp - 10, 86, 1.9); T('shielded', xp - 3, 116, 1.5)
TERM(210, 120, 1.0); TERM(230, 120, 1.0); T('M', 208.5, 124, 1.9); T('L+', 228, 124, 1.9)
W([(210, 118.7), (210, 70)]); W([(230, 118.7), (230, 80)]); W([(210, 70), (395, 70)]); W([(225, 80), (395, 80)]); J(210, 70); J(230, 80)
T('0 V (200)', 300, 72, 2.0); T('+24 V (211)', 300, 82, 2.0)
T('ANALOG SIGNAL SCALING', 265, 272, 2.8)
table(265, 269, [13, 38, 22, 33, 34], ['Ch.', 'Tag', 'Signal', 'Range', 'Device'], [[a[0], a[1], a[4], a[5], a[2]] for a in AI] + [[a[0], a[1], a[4], a[5].replace(' of max. speed', ''), a[2]] for a in AO], rh=5.6, h=1.9, hh=2.0)
notes(265, 222, ['NOTES', '1. 2-wire loop-powered transmitters,', '    4-20 mA (below 3.6 mA / above', '    21 mA = wire break / fault).', '2. Shielded twisted pairs; shields', '    bonded to PE at the cabinet end.', '3. Speed reference 0-10 V to drives;', '    run/stop and fault via digital I/O,', '    diagnostics via Modbus RTU.', '4. Level setpoints (suggested):', '    LL 0.5 m, L 1.0 m, H 4.5 m,', '    HH 4.8 m (float -B7/-B8 backup).'], 2.0, 4.6)

# ======================================================== SHEET 10 : COMMUNICATION
frame(10)
R(15, 90, 335, 275, 'FIELD', linetype='DASHED'); T('-A0 CONTROL PANEL (zone: OT / control network)', 18, 277, 2.4)
def dev(x1, y1, x2, y2, l1, l2=''):
    R(x1, y1, x2, y2); T(l1, x1 + 2, y2 - 6, 2.4)
    if l2: T(l2, x1 + 2, y2 - 11, 1.8)
dev(25, 215, 105, 245, '-A3 HMI', '7 in touch panel')
dev(130, 215, 230, 245, '-N1 Ethernet switch', '5 ports, 24 V DC')
dev(255, 215, 330, 245, '-A4 IIoT gateway', 'LTE, firewall, VPN')
dev(130, 150, 230, 180, '-A1 PLC CPU', 'ETH1, COM1 (RS-485)')
dev(255, 165, 330, 190, '-XS2 service port', 'RJ45 on door')
W([(105, 230), (130, 230)], 'WIRE_ETH'); W([(230, 230), (255, 230)], 'WIRE_ETH'); W([(180, 215), (180, 181.3)], 'WIRE_ETH')
W([(215, 215), (215, 200), (292, 200), (292, 190)], 'WIRE_ETH')
for x, y in [(105, 230), (130, 230), (230, 230), (255, 230), (180, 215), (180, 180), (215, 215), (292, 190)]: TERM(x, y, 0.9)
T('Cat.6A', 108, 232, 1.6); T('Cat.6A', 232, 232, 1.6); T('Cat.6A', 182, 197, 1.6)
dev(340, 215, 405, 245, 'Cloud / SCADA', 'MQTT broker (TLS)'); W([(330, 230), (340, 230)], 'WIRE_ETH'); L((318, 245), (318, 255)); L((312, 255), (324, 255)); L((318, 255), (312, 261)); L((318, 255), (324, 261)); T('-ANT1', 325, 252, 1.8)
W([(318, 245), (318, 245)])
# RS-485 chain
W([(150, 148.7), (150, 110), (165, 110)], 'WIRE_485'); TERM(150, 150, 0.9)
for (x1, x2, nm, idn) in [(165, 200, '-U1', 'ID 1'), (210, 245, '-U2', 'ID 2'), (255, 290, '-PM1', 'ID 3')]:
    R(x1, 95, x2, 125); T(nm, x1 + 2, 117, 2.3); T(idn, x1 + 2, 111, 1.8); T('RS-485', x1 + 2, 99, 1.7)
for xa, xb in [(200, 210), (245, 255)]: W([(xa, 110), (xb, 110)], 'WIRE_485')
W([(290, 110), (300, 110)], 'WIRE_485'); R(300, 106, 312, 114); T('120R', 302, 109, 1.6)
T('RS-485 Modbus RTU bus (901 A / 902 B / 903 SG), 19200 baud 8E1, shielded twisted pair,', 18, 132, 1.9)
T('daisy chain, terminated at both ends (120 ohm), PLC end with bias.', 18, 128, 1.9)
table(20, 86, [30, 26, 40, 84], ['Device', 'Interface', 'Address', 'Remarks'], [list(c) for c in COMMS], rh=6.0, h=1.7, hh=1.9)
T('DATA FLOW AND SECURITY CONCEPT', 22, 208, 2.6)
notes(22, 200, ['1. PLC publishes process data (levels, pressure,', '   flow, energy, alarms) to -A4 over OPC UA.', '2. -A4 sends JSON via MQTT over TLS to the', '   cloud broker; outbound connection only.', '3. No inbound port forwarding; remote access', '   through VPN with per-user credentials.', '4. OT network separate from corporate IT;', '   zones and conduits per IEC 62443-3-2.', '5. E-stop and STO stay hard-wired and are', '   independent of all network functions.'], 1.8, 4.3)

# ======================================================== SHEET 11 : TERMINAL PLAN
frame(11)
terms = build_terminals()
chunks = [[t for t in terms if t[0] in ('X0', 'X1')], [t for t in terms if t[0] in ('X2', 'X3')], [t for t in terms if t[0] in ('X4', 'X6')]]
for ci, ch in enumerate(chunks):
    table(12 + 130 * ci, 280, [16, 12, 34, 56], ['Term.', 'Wire', 'Internal', 'External / function'],
          [[f'{s}:{n}', w, i, e] for s, n, w, i, e in ch], rh=8.0, h=1.7, hh=1.9)

# ======================================================== SHEET 12 : BOM
frame(12)
bomrows = [[str(i + 1), r, str(q), d, rem] for i, (r, q, d, rem) in enumerate(BOM)]
table(12, 281, [9, 28, 8, 238, 102], ['Pos', 'Ref.', 'Qty', 'Description', 'Standard / remark'], bomrows, rh=5.35, h=1.9, hh=2.1)
T('Vendor-neutral specification. Order numbers to be selected for the final site and local approvals.', 12, 14.5, 2.0)

# ======================================================== SHEET 13 : PANEL LAYOUT
frame(13)
S = 0.2   # scale 1:5
def D(v): return v * S
ex, ey = 30, 62          # door view origin (enclosure outer bottom-left)
px, py = 215, 62         # plate view origin
T('FRONT VIEW (DOOR) - scale 1:5', ex, 279, 2.8); T('MOUNTING PLATE - scale 1:5', px, 279, 2.8)
R(ex, ey, ex + D(800), ey + D(1000)); R(px, ey, px + D(800), ey + D(1000)); R(px + D(50), ey + D(50), px + D(750), ey + D(950), 'FIELD', linetype='DASHED')
def part(ox, oy, x, y, w, h, label, hh=1.7):
    R(ox + D(x), oy + D(y), ox + D(x + w), oy + D(y + h)); T(label, ox + D(x) + 0.8, oy + D(y + h) - 3.2, hh)
# door
part(ex, ey, 220, 560, 360, 260, '-A3 HMI 7 in', 2.0)
for k, (lab, x, y, d) in enumerate([('S0', 100, 800, 60), ('S1', 100, 650, 40), ('S2', 100, 530, 30), ('S3', 100, 430, 30), ('S4', 200, 380, 30), ('S5', 300, 380, 30), ('S6', 400, 380, 30)]):
    C(ex + D(x + d / 2), ey + D(y + d / 2), D(d) / 2); T('-' + lab, ex + D(x) + D(d) / 2 - 3, ey + D(y) - 5, 1.7)
part(ex, ey, 600, 80, 150, 150, '-E1 fan/filter', 1.7); part(ex, ey, 600, 780, 130, 130, 'exhaust filter', 1.6)
T('(Pushbutton row: S4 S5 S6 at 380 mm height)', ex, ey - 4.5, 1.7)
# plate  (plate origin 50,50 in enclosure coordinates)
O = (px + D(50), ey + D(50))
def pp(x, y, w, h, lab, hh=1.6): part(O[0], O[1], x, y, w, h, lab, hh)
pp(20, 760, 72, 90, '-Q0'); pp(105, 760, 72, 90, '-PM1'); pp(190, 760, 72, 90, '-Q6'); pp(275, 760, 72, 90, '-F0 SPD')
pp(360, 760, 40, 90, '-Q1'); pp(405, 760, 40, 90, '-Q2'); pp(450, 760, 36, 90, '-Q3'); pp(490, 760, 36, 90, '-Q4'); pp(530, 760, 36, 90, '-Q5')
pp(20, 430, 190, 290, '-U1 VFD'); pp(230, 430, 190, 290, '-U2 VFD')
pp(445, 600, 70, 120, '-G1 PSU'); pp(525, 600, 55, 120, '-G2 UPS'); pp(445, 450, 135, 100, '-BAT1')
pp(20, 340, 100, 70, '-F1..F5'); pp(130, 340, 50, 70, '-K10'); pp(190, 340, 170, 70, '-A1 PLC'); pp(365, 340, 50, 70, '-A2')
pp(20, 230, 150, 70, '-K1..-K8'); pp(180, 230, 50, 70, '-N1'); pp(240, 230, 120, 70, '-A4 gateway')
pp(20, 90, 620, 60, '-X0 ... -X6 terminal rails and PE bar')
T('Wire duct on all sides (60 x 60), DIN rails 35 mm', px, ey - 4.5, 1.7)
# dims
L((ex, ey + D(1000) + 6), (ex + D(800), ey + D(1000) + 6), 'NOTES'); T('800', ex + D(400) - 3, ey + D(1000) + 8, 2)
L((ex - 6, ey), (ex - 6, ey + D(1000)), 'NOTES'); T('1000', ex - 14, ey + D(500), 2, rot=90)
T('Enclosure 1000 x 800 x 300 mm (H x W x D), IP54. Plate 900 x 700 mm.', 30, 18, 2.0)
T('Thermal: total dissipation ~485 W -> filter fan >= 230 m3/h (see docs/design_basis.md).', 30, 13.5, 2.0)

# ------------------------------------------------------------ viewport layouts (AutoCAD paper space tabs)
try:
    for n in range(1, NSHEETS + 1):
        lay = doc.layouts.new(f'Sheet {n:02d}')
        lay.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units='mm')
        lay.add_viewport(center=(210, 148.5), size=(420, 297), view_center_point=((n - 1) * 450 + 210, 148.5), view_height=297)
except Exception as exc:
    print('layouts skipped:', exc)

# ------------------------------------------------------------ outputs
dxf_path = ROOT / 'drawings' / 'dxf' / 'SPS-01_electrical_schematic.dxf'
dxf_path.parent.mkdir(parents=True, exist_ok=True)
doc.saveas(dxf_path)
print('saved', dxf_path)

def write_csv(name, header, rows):
    p = ROOT / 'data' / name
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
write_csv('io_list.csv', ['type', 'address', 'tag', 'device', 'wire', 'description'],
          [['DI', d[0], d[1], d[2], 301 + i, d[5]] for i, d in enumerate(DI)] +
          [['DO', d[0], d[1], d[2], 401 + i, d[5]] for i, d in enumerate(DO)] +
          [['AI', a[0], a[1], a[2], 601 + i, f'{a[3]}; {a[4]} = {a[5]}'] for i, a in enumerate(AI)] +
          [['AO', a[0], a[1], a[2], 701 + 10 * i, f'{a[3]}; {a[4]} = {a[5]}'] for i, a in enumerate(AO)])
write_csv('terminal_plan.csv', ['strip', 'terminal', 'wire', 'internal', 'external'], [list(t) for t in terms])
write_csv('bill_of_materials.csv', ['item', 'reference', 'qty', 'description', 'standard_remark'], [[i + 1, *b] for i, b in enumerate([(r, q, d, rem) for r, q, d, rem in BOM])])
write_csv('cable_schedule.csv', ['cable', 'from', 'to', 'function', 'type', 'remarks'], [list(c) for c in CABLES])
write_csv('comms_plan.csv', ['device', 'interface', 'address', 'remarks'], [list(c) for c in COMMS])
write_csv('dc_load_budget.csv', ['load', 'branch', 'current_A'], [list(l) for l in LOADS])
print('csv written')

if '--no-render' not in sys.argv:
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy
    def ent_x(e):
        t = e.dxftype()
        try:
            if t in ('LINE',): return e.dxf.start.x
            if t in ('CIRCLE',): return e.dxf.center.x
            if t in ('TEXT', 'INSERT'): return e.dxf.insert.x
            if t == 'LWPOLYLINE': return e.get_points('xy')[0][0]
            if t == 'HATCH': return e.paths[0].vertices[0][0]
        except Exception:
            return None
        return None
    pdf_path = ROOT / 'drawings' / 'pdf' / 'SPS-01_electrical_schematic.pdf'
    png_dir = ROOT / 'drawings' / 'png'; png_dir.mkdir(parents=True, exist_ok=True)
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE)
    with PdfPages(pdf_path) as pdf:
        for n in range(1, NSHEETS + 1):
            lo, hi = (n - 1) * 450 - 5, (n - 1) * 450 + 425
            fig = plt.figure(figsize=(16.54, 11.69)); ax = fig.add_axes([0, 0, 1, 1])
            Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(
                msp, filter_func=lambda e: (lambda x: x is not None and lo <= x <= hi)(ent_x(e)))
            fig.set_size_inches(16.54, 11.69); ax.set_position([0, 0, 1, 1])
            ax.set_xlim((n - 1) * 450, (n - 1) * 450 + 420); ax.set_ylim(0, 297); ax.set_aspect('auto')
            pdf.savefig(fig); fig.savefig(png_dir / f'sheet_{n:02d}.png', dpi=100); plt.close(fig)
    print('saved', pdf_path)
