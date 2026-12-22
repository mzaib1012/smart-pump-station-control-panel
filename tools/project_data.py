"""Single source of truth for the SPS-01 project (I/O, terminals, BOM, cables).
Drawings, CSV files and documentation are all generated from this data."""

PROJECT = dict(
    title='Smart Booster Pump Station - Control Panel',
    short='SPS-01',
    docno='MZ-SPS-001',
    author='Muhammad Zaib',
    date='07 Nov 2026',
    date_long='7 November 2026',
    date_iso='2026-11-07',
    rev='A',
)

SHEETS = [
    'Cover and drawing index',
    'Notes, legend and conventions',
    'Incoming supply and power distribution',
    'Pump drives U1 / U2 and motors M1 / M2',
    '24 V DC supply, UPS and distribution',
    'Emergency stop and safe torque off',
    'PLC supply and digital inputs (16 DI)',
    'Digital outputs (8 DO) and interposing relays',
    'Analog I/O (4 AI / 2 AO)',
    'Communication architecture and network plan',
    'Terminal plan',
    'Bill of materials',
    'Panel layout (door and mounting plate)',
]

# addr, tag, device, symbol, short description, long description, field terminal?
DI = [
    ('I0.0', 'xSafetyOk',     '-K10:33/34', 'CONTACT_NO', 'Safety relay enabled',   'Safety relay K10 enabled (aux contact, closed = E-stop circuit healthy)', False),
    ('I0.1', 'xAckPb',        '-S3',        'PB_NO',      'Alarm acknowledge PB',   'Alarm acknowledge pushbutton (door)', True),
    ('I0.2', 'xSelAuto',      '-S1:13/14',  'SEL_NO',     'Selector AUTO',          'Mode selector, position AUTO', True),
    ('I0.3', 'xSelManual',    '-S1:23/24',  'SEL_NO',     'Selector MANUAL',        'Mode selector, position MANUAL', True),
    ('I0.4', 'xP1StartPb',    '-S4',        'PB_NO',      'Pump 1 start PB',        'Pump 1 manual start pushbutton (door)', True),
    ('I0.5', 'xP2StartPb',    '-S5',        'PB_NO',      'Pump 2 start PB',        'Pump 2 manual start pushbutton (door)', True),
    ('I0.6', 'xStopPbNc',     '-S6',        'PB_NC',      'Stop PB (NC)',           'Stop pushbutton, normally closed (fail-safe, door)', True),
    ('I0.7', 'xVfd1Ok',       '-U1:R1A/R1C','CONTACT_NO', 'Drive 1 OK',             'Drive 1 relay output, closed = drive healthy', False),
    ('I1.0', 'xVfd2Ok',       '-U2:R1A/R1C','CONTACT_NO', 'Drive 2 OK',             'Drive 2 relay output, closed = drive healthy', False),
    ('I1.1', 'xLvlLowLowOk',  '-B7',        'CONTACT_NC', 'Float LL (closed=OK)',   'Low-low level float switch, closed = water above dry-run level', True),
    ('I1.2', 'xLvlHighHighOk','-B8',        'CONTACT_NC', 'Float HH (closed=OK)',   'High-high level float switch, closed = below overflow level', True),
    ('I1.3', 'xDoorClosed',   '-B4',        'POSN_NO',    'Door closed switch',     'Cabinet door position switch, closed = door closed', False),
    ('I1.4', 'xSpdOk',        '-F0:AUX',    'CONTACT_NO', 'Surge protector OK',     'SPD status contact, closed = protection intact', False),
    ('I1.5', 'xPsuDcOk',      '-G1:13/14',  'CONTACT_NO', '24 V PSU DC-OK',         '24 V supply DC-OK contact', False),
    ('I1.6', 'xUpsMainsOk',   '-G2:13/14',  'CONTACT_NO', 'UPS mains OK',           'DC-UPS contact, closed = mains present (open = on battery)', False),
    ('I1.7', 'xCabTempOk',    '-B5',        'THERMO_NC',  'Cabinet temp OK',        'Cabinet over-temperature thermostat, closed = temperature OK', False),
]

# addr, tag, relay, kind, load ref, description
DO = [
    ('Q0.0', 'xPump1Run',   '-K1', 'vfd',   '-U1:DI1', 'Pump 1 RUN command to drive 1'),
    ('Q0.1', 'xPump2Run',   '-K2', 'vfd',   '-U2:DI1', 'Pump 2 RUN command to drive 2'),
    ('Q0.2', 'xVfdReset',   '-K3', 'vfd2',  '-U1/U2:DI3', 'Fault reset command to drives 1 and 2'),
    ('Q0.3', 'xInletValve', '-K4', 'VALVE', '-Y1', 'Make-up (inlet) solenoid valve 24 V DC'),
    ('Q0.4', 'xBeaconGrn',  '-K5', 'LAMP',  '-H1', 'Signal tower green: station running'),
    ('Q0.5', 'xBeaconRed',  '-K6', 'LAMP',  '-H2', 'Signal tower red: alarm active'),
    ('Q0.6', 'xHorn',       '-K7', 'HORN',  '-H3', 'Audible alarm (horn)'),
    ('Q0.7', 'xSpare',      '-K8', 'SPARE', 'spare', 'Spare output, wired to terminals for future use'),
]

# ch, tag, device, description, range text, eng. range
AI = [
    ('AI0', 'rTankLevel',     '-B1', 'Suction tank level (submersible transmitter)', '4-20 mA', '0-5.0 m'),
    ('AI1', 'rDischPressure', '-B2', 'Discharge pressure transmitter',               '4-20 mA', '0-10 bar'),
    ('AI2', 'rSuctPressure',  '-B3', 'Suction pressure transmitter',                 '4-20 mA', '0-6 bar'),
    ('AI3', 'rFlow',          '-B9', 'Discharge flow meter (electromagnetic)',       '4-20 mA', '0-50 m3/h'),
]
AO = [
    ('AO0', 'rP1SpeedRef', '-U1:AI1', 'Pump 1 speed reference', '0-10 V', '0-100 % of max. speed'),
    ('AO1', 'rP2SpeedRef', '-U2:AI1', 'Pump 2 speed reference', '0-10 V', '0-100 % of max. speed'),
]

# 24 V load budget: (load, branch, amps)
LOADS = [
    ('PLC CPU -A1 + analog module -A2', 'F1', 0.60),
    ('Digital input field devices (16 x ~10 mA)', 'F1', 0.16),
    ('Analog transmitter loops (4 x 20 mA)', 'F2', 0.08),
    ('Interposing relay coils -K1..-K8', 'F3', 0.20),
    ('Inlet solenoid valve -Y1 (12 W)', 'F3', 0.50),
    ('Signal tower and horn -H1..-H3', 'F3', 0.35),
    ('Safety relay -K10', 'F4', 0.15),
    ('HMI -A3', 'F5', 0.60),
    ('Ethernet switch -N1', 'F5', 0.25),
    ('IIoT gateway -A4', 'F5', 0.50),
]
FUSES = {'F1': ('2 A', '211', 'PLC, I/O, analog module'),
         'F2': ('2 A', '212', 'Analog loop supply'),
         'F3': ('4 A', '213', 'Relay outputs, valve, beacons'),
         'F4': ('2 A', '214', 'Safety relay'),
         'F5': ('4 A', '215', 'Network: switch, HMI, gateway')}
UPS_CHARGE_A = 1.5

def build_terminals():
    """Return list of terminal rows: (strip, no, wire, internal, external)."""
    rows = []
    for n, (lab, w) in enumerate([('L1', 'L1'), ('L2', 'L2'), ('L3', 'L3'), ('N', 'N'), ('PE', 'PE')], 1):
        rows.append(('X0', n, w, '-Q0 / PE bar', 'Mains supply ' + lab))
    n = 0
    for i, d in enumerate(DI):
        if d[6]:
            n += 1; rows.append(('X1', n, '211', 'Rail 211 (+24 V)', f'Supply to {d[2]}'))
            n += 1; rows.append(('X1', n, str(301 + i), f'-A1 {d[0]}', f'Signal from {d[2]}'))
    n = 0
    for k, d in enumerate([x for x in DO if x[3] in ('VALVE', 'LAMP', 'HORN', 'SPARE')]):
        n += 1; rows.append(('X2', n, str(504 + k), f'{d[2]}:13/14', f'Output to {d[4]}'))
    for k, d in enumerate([x for x in DO if x[3] in ('VALVE', 'LAMP', 'HORN', 'SPARE')]):
        n += 1; rows.append(('X2', n, '200', '0 V rail', f'0 V return of {d[4]}'))
    n = 0
    for k, a in enumerate(AI):
        n += 1; rows.append(('X3', n, str(611 + k), 'Rail 212 (+24 V)', f'Loop supply to {a[2]}'))
        n += 1; rows.append(('X3', n, str(601 + k), f'-A2 {a[0]}+', f'Signal from {a[2]}'))
        n += 1; rows.append(('X3', n, 'PE', 'PE bar', f'Cable shield {a[2]}'))
    n = 0
    for m, (u, mm) in enumerate([('U1', 'M1'), ('U2', 'M2')]):
        base = 115 if m == 0 else 125
        for lab, off in [('U', 0), ('V', 1), ('W', 2)]:
            n += 1; rows.append(('X4', n, str(base + 0 + off + (0 if m == 0 else 0)), f'-{u}:{lab}', f'Motor -{mm} {lab}1'))
        n += 1; rows.append(('X4', n, 'PE', 'PE bar', f'Motor -{mm} PE'))
        n += 1; rows.append(('X4', n, '921' if m == 0 else '923', f'-{u}:PTC1', f'PTC thermistor -{mm}'))
        n += 1; rows.append(('X4', n, '922' if m == 0 else '924', f'-{u}:PTC2', f'PTC thermistor -{mm}'))
    n = 0
    for lab, w, i, e in [('S0.1', '801', 'K10:S11', 'E-stop ch.1 in'), ('S0.1', '802', 'K10:S12', 'E-stop ch.1 out'),
                         ('S0.2', '803', 'K10:S21', 'E-stop ch.2 in'), ('S0.2', '804', 'K10:S22', 'E-stop ch.2 out'),
                         ('S2', '805', 'K10:S33', 'Reset PB'), ('S2', '806', 'K10:S34', 'Reset PB')]:
        n += 1; rows.append(('X6', n, w, '-' + i, f'-{lab} {e}'))
    return rows

BOM = [
 ('-Q0',  1, 'Switch-disconnector 3P+N, 40 A, door-coupled lockable handle', 'IEC 60947-3'),
 ('-PM1', 1, 'Energy meter 3P+N, direct connection 65 A, Modbus RTU (RS-485)', 'IEC 62053-21, class 1'),
 ('-Q6',  1, 'MCB 4P C20 A, 10 kA (back-up of SPD)', 'IEC 60898-1 / 60947-2'),
 ('-F0',  1, 'Surge protective device type 2, 3P+N (TN-S), remote signal contact', 'IEC 61643-11'),
 ('-Q1, -Q2', 2, 'MCB 3P C16 A, 10 kA (drive feeders)', 'IEC 60947-2'),
 ('-Q3',  1, 'MCB 1P+N C6 A, 10 kA (24 V PSU feeder)', 'IEC 60898-1'),
 ('-Q4',  1, 'RCBO 1P+N B10 A, 30 mA, 10 kA (service socket)', 'IEC 61009-1'),
 ('-Q5',  1, 'MCB 1P+N C2 A (cabinet fan)', 'IEC 60898-1'),
 ('-U1, -U2', 2, 'Variable frequency drive 5.5 kW, 400 V 3~, EMC filter, STO, RS-485 Modbus RTU, PTC input, relay output', 'IEC 61800-5-1/-2'),
 ('-G1',  1, 'Power supply 230 V AC / 24 V DC, 10 A, DC-OK relay contact', 'IEC 61558-2-16'),
 ('-G2',  1, 'DC-UPS module 24 V / 10 A, battery management, alarm relay contact', ''),
 ('-BAT1',1, 'Battery 24 V / 7 Ah (2 x 12 V VRLA), fused', ''),
 ('-F1, -F2, -F4', 3, 'Electronic DC circuit protector 24 V, 2 A (or DC-rated MCB)', 'verify trip vs PSU current'),
 ('-F3, -F5', 2, 'Electronic DC circuit protector 24 V, 4 A (or DC-rated MCB)', 'verify trip vs PSU current'),
 ('-A1',  1, 'PLC CPU 24 V DC, 16 DI / 8 DO (sourcing), 2 x Ethernet, 1 x RS-485, IEC 61131-3', 'vendor-neutral spec'),
 ('-A2',  1, 'Analog I/O module, 4 AI (0/4-20 mA), 2 AO (0-10 V)', ''),
 ('-A3',  1, 'HMI panel 7 in touch, 24 V DC, Ethernet', ''),
 ('-A4',  1, 'Industrial IoT gateway/router: LTE, firewall, VPN, MQTT/OPC UA, 24 V DC', 'IEC 62443 zone boundary'),
 ('-N1',  1, 'Industrial Ethernet switch, 5 ports, 24 V DC', ''),
 ('-K10', 1, 'Safety relay 24 V DC, dual channel, 2 safe NO + 1 aux NO, manual monitored reset', 'ISO 13849-1 Cat.3 / PL d'),
 ('-K1..-K8', 8, 'Interposing relay 24 V DC coil, 1 NO (K3: 2 NO), with socket', ''),
 ('-V1..-V8', 8, 'Flyback diode 1N4007 (or socket with integrated diode)', ''),
 ('-S0',  1, 'Emergency stop pushbutton, 2 NC, 40 mm mushroom, twist release', 'IEC 60947-5-5'),
 ('-S1',  1, 'Selector switch 3-position (MANUAL-0-AUTO), 2 NO', ''),
 ('-S2..-S5', 4, 'Pushbutton 22 mm, 1 NO (S2 blue reset, S3 white ack, S4/S5 black)', 'IEC 60204-1 cl. 10.2'),
 ('-S6',  1, 'Pushbutton 22 mm, 1 NC, red (stop)', 'IEC 60204-1 cl. 10.2'),
 ('-H1..-H3', 1, 'Signal tower 2-tier LED (green/red) with buzzer, 24 V DC', ''),
 ('-Y1',  1, 'Solenoid valve 24 V DC (make-up water)', 'field'),
 ('-B1',  1, 'Submersible level transmitter 0-5 m, 4-20 mA, 2-wire', 'field'),
 ('-B2, -B3', 2, 'Pressure transmitters 0-10 bar and 0-6 bar, 4-20 mA, 2-wire', 'field'),
 ('-B9',  1, 'Electromagnetic flow meter, 4-20 mA output', 'field'),
 ('-B7, -B8', 2, 'Float switches, NC (low-low, high-high level)', 'field'),
 ('-B4',  1, 'Door position switch (cabinet door)', ''),
 ('-B5, -B6', 2, 'Thermostat NC (over-temp alarm) and NO (fan control)', ''),
 ('-E1',  1, 'Fan and filter unit 230 V, >= 230 m3/h, with exhaust filter', 'see design basis'),
 ('-XS1', 1, 'Service socket 230 V, DIN-rail mount (via RCBO -Q4)', ''),
 ('-XS2, -ANT1', 2, 'RJ45 feed-through (service port) and bulkhead LTE antenna', ''),
 ('-X0..-X6', 1, 'Terminal blocks: 16 mm2 (X0), 2.5 mm2 spring-clamp (X1-X6), PE terminals', 'set'),
 ('-A0',  1, 'Wall-mount steel enclosure 1000 x 800 x 300 mm, IP54, mounting plate', ''),
 ('-',    1, 'Wire duct, DIN rails, ferrules, glands (EMC for motor cables), labels', 'set'),
]

CABLES = [
 ('W01', 'Supply', '-X0', 'Mains 400 V', '5G10 mm2', 'Incoming supply, TN-S'),
 ('W11', '-U1 / -X4:1-4', '-M1', 'Motor 1', '4G2.5 mm2 shielded VFD cable', '360 deg EMC gland both ends'),
 ('W12', '-U1 / -X4:5-6', '-M1 PTC', 'Motor 1 PTC', '2x0.75 mm2 shielded', ''),
 ('W21', '-U2 / -X4:7-10', '-M2', 'Motor 2', '4G2.5 mm2 shielded VFD cable', '360 deg EMC gland both ends'),
 ('W22', '-U2 / -X4:11-12', '-M2 PTC', 'Motor 2 PTC', '2x0.75 mm2 shielded', ''),
 ('W31', '-X3:1-3', '-B1', 'Level transmitter', '2x0.75 mm2 shielded pair', 'Shield at cabinet end only'),
 ('W32', '-X3:4-6', '-B2', 'Discharge pressure', '2x0.75 mm2 shielded pair', ''),
 ('W33', '-X3:7-9', '-B3', 'Suction pressure', '2x0.75 mm2 shielded pair', ''),
 ('W34', '-X3:10-12', '-B9', 'Flow meter', '2x0.75 mm2 shielded pair', ''),
 ('W41', '-X1:13-16', '-B7, -B8', 'Float switches', '4x0.75 mm2', ''),
 ('W42', '-X2:1,6', '-Y1', 'Inlet valve', '2x0.75 mm2', ''),
 ('W43', '-X2:2-4,7-9', '-H1..-H3', 'Signal tower', '5x0.75 mm2', ''),
 ('W51', '-A1 COM1', '-U1, -U2, -PM1', 'RS-485 Modbus', '1x2x0.34 mm2 shielded twisted pair, 120 ohm', 'Daisy chain, terminated both ends'),
 ('W52', '-N1', '-A1, -A3, -A4, -XS2', 'Ethernet', 'Cat.6A S/FTP', 'Patch cables in panel'),
 ('W53', '-A4', '-ANT1', 'LTE antenna', 'Coax 50 ohm, SMA', ''),
]

COMMS = [
 ('-A1 PLC',      'Ethernet ETH1', '192.168.10.10/24', 'Modbus RTU master, OPC UA server'),
 ('-A3 HMI',      'Ethernet',      '192.168.10.20/24', 'Operator interface'),
 ('-A4 Gateway',  'Ethernet LAN',  '192.168.10.1/24',  'Default gateway, MQTT TLS (outbound only)'),
 ('-N1 Switch',   '-',             'unmanaged',        '5-port, no IP'),
 ('-XS2 Service', 'Ethernet',      '192.168.10.99/24', 'Reserved for engineering laptop'),
 ('-U1 Drive 1',  'RS-485',        'Modbus ID 1',      '19200 baud, 8E1'),
 ('-U2 Drive 2',  'RS-485',        'Modbus ID 2',      '19200 baud, 8E1'),
 ('-PM1 Meter',   'RS-485',        'Modbus ID 3',      '19200 baud, 8E1'),
]
