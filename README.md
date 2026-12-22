# Smart Booster Pump Station - Control Panel (SPS-01)

**Complete electrical design package for a 2 x 5.5 kW variable-speed booster pump station**
Author: **Muhammad Zaib** - Electrical and Electronics Engineer - Rev A - 7 November 2026 - Doc. no. `MZ-SPS-001`

> A vendor-neutral, standards-based control panel design: 13-sheet IEC schematic set (DXF + PDF), I/O list, terminal plan,
> cable schedule, bill of materials, design calculations, functional description, safety concept, IIoT/cybersecurity
> architecture and commissioning checklist - all generated from one data source with Python.

![Power distribution](drawings/png/sheet_03.png)

## Why this project

Modern industrial clients ask for more than "a PLC that switches outputs". This project shows the complete chain from
**incoming 400 V supply to cloud data**, the way a real panel is specified, drawn, verified and handed over:

| Topic | What is covered |
|---|---|
| Power and protection | Door-coupled main disconnector, SPD with back-up, drive feeders, RCD-protected service socket, energy metering |
| Drives and motors | 2 x 5.5 kW VFDs, EMC-correct motor cabling, PTC motor protection, Modbus RTU diagnostics, hard-wired run/reset/speed |
| Functional safety | Dual-channel emergency stop to Safe Torque Off (target PL d, Cat. 3), manual monitored reset |
| Control power | 24 V DC PELV supply with DC-UPS, five protected branches, calculated load budget |
| PLC engineering | 16 DI / 8 DO / 4 AI / 2 AO, fail-safe signalling, flyback-protected relay interface, tag-ready I/O list |
| Industry 4.0 | Gateway with outbound-only MQTT over TLS, OPC UA, zone/conduit concept per IEC 62443 |
| Documentation quality | IEC 61082 sheets, IEC 81346 designations, wire/terminal numbering, BOM, cable schedule, test plan |

## Station overview

```mermaid
flowchart LR
  M[400 V mains] --> Q0[Q0 main switch] --> PM1[PM1 energy meter]
  PM1 --> Q1[Q1] --> U1[U1 VFD] --> M1((M1 pump 1))
  PM1 --> Q2[Q2] --> U2[U2 VFD] --> M2((M2 pump 2))
  PM1 --> Q3[Q3] --> G1[G1 24 V PSU] --> G2[G2 DC-UPS] --> DC[24 V branches F1-F5]
  DC --> A1[A1 PLC + A2 analog]
  S0[S0 E-stop] --> K10[K10 safety relay] -. STO .-> U1
  K10 -. STO .-> U2
  A1 -- 0-10 V, RUN, RESET --> U1
  A1 -- 0-10 V, RUN, RESET --> U2
  A1 -- Modbus RTU --> U1
  A1 --- N1[N1 switch] --- A3[A3 HMI]
  N1 --- A4[A4 IIoT gateway] -- MQTT TLS --> Cloud[(Cloud / SCADA)]
```

**Process:** two parallel booster pumps draw water from a suction tank and hold the discharge pressure. The PLC runs
duty/standby (alternating lead pump), supervises tank level, pressures, flow, drive health and cabinet condition, and
publishes data (including energy) to the cloud. See [`docs/functional_description.md`](docs/functional_description.md).

## Drawing set

PDF (print-ready, A3): [`drawings/pdf/SPS-01_electrical_schematic.pdf`](drawings/pdf/SPS-01_electrical_schematic.pdf)
- DXF (editable in AutoCAD, BricsCAD, DraftSight, LibreCAD, QCAD): [`drawings/dxf/SPS-01_electrical_schematic.dxf`](drawings/dxf/SPS-01_electrical_schematic.dxf)

| Sheet | Title |
|---|---|
| 01 | Cover and drawing index |
| 02 | Notes, legend and conventions |
| 03 | Incoming supply and power distribution |
| 04 | Pump drives U1 / U2 and motors M1 / M2 |
| 05 | 24 V DC supply, UPS and distribution |
| 06 | Emergency stop and safe torque off |
| 07 | PLC supply and digital inputs (16 DI) |
| 08 | Digital outputs (8 DO) and interposing relays |
| 09 | Analog I/O (4 AI / 2 AO) |
| 10 | Communication architecture and network plan |
| 11 | Terminal plan |
| 12 | Bill of materials |
| 13 | Panel layout (door and mounting plate) |

| | | |
|---|---|---|
| ![](drawings/png/sheet_04.png) | ![](drawings/png/sheet_06.png) | ![](drawings/png/sheet_08.png) |
| Pump drives and motors | Emergency stop and STO | Digital outputs and relays |

The DXF contains all sheets side by side in model space (450 mm pitch) and one paper-space tab per sheet
(`Sheet 01` ... `Sheet 13`). To obtain a `.dwg`, open the DXF in AutoCAD or BricsCAD and use **Save As**.

## I/O summary

**Digital inputs (24 V DC, sinking, group common tied to 0 V)**

| Addr. | Tag | Device | Function |
|---|---|---|---|
| I0.0 | `xSafetyOk` | -K10:33/34 | Safety relay K10 enabled (aux contact, closed = E-stop circuit healthy) |
| I0.1 | `xAckPb` | -S3 | Alarm acknowledge pushbutton (door) |
| I0.2 | `xSelAuto` | -S1:13/14 | Mode selector, position AUTO |
| I0.3 | `xSelManual` | -S1:23/24 | Mode selector, position MANUAL |
| I0.4 | `xP1StartPb` | -S4 | Pump 1 manual start pushbutton (door) |
| I0.5 | `xP2StartPb` | -S5 | Pump 2 manual start pushbutton (door) |
| I0.6 | `xStopPbNc` | -S6 | Stop pushbutton, normally closed (fail-safe, door) |
| I0.7 | `xVfd1Ok` | -U1:R1A/R1C | Drive 1 relay output, closed = drive healthy |
| I1.0 | `xVfd2Ok` | -U2:R1A/R1C | Drive 2 relay output, closed = drive healthy |
| I1.1 | `xLvlLowLowOk` | -B7 | Low-low level float switch, closed = water above dry-run level |
| I1.2 | `xLvlHighHighOk` | -B8 | High-high level float switch, closed = below overflow level |
| I1.3 | `xDoorClosed` | -B4 | Cabinet door position switch, closed = door closed |
| I1.4 | `xSpdOk` | -F0:AUX | SPD status contact, closed = protection intact |
| I1.5 | `xPsuDcOk` | -G1:13/14 | 24 V supply DC-OK contact |
| I1.6 | `xUpsMainsOk` | -G2:13/14 | DC-UPS contact, closed = mains present (open = on battery) |
| I1.7 | `xCabTempOk` | -B5 | Cabinet over-temperature thermostat, closed = temperature OK |

**Digital outputs (24 V DC sourcing, relay-isolated)**

| Addr. | Tag | Relay | Function |
|---|---|---|---|
| Q0.0 | `xPump1Run` | -K1 | Pump 1 RUN command to drive 1 |
| Q0.1 | `xPump2Run` | -K2 | Pump 2 RUN command to drive 2 |
| Q0.2 | `xVfdReset` | -K3 | Fault reset command to drives 1 and 2 |
| Q0.3 | `xInletValve` | -K4 | Make-up (inlet) solenoid valve 24 V DC |
| Q0.4 | `xBeaconGrn` | -K5 | Signal tower green: station running |
| Q0.5 | `xBeaconRed` | -K6 | Signal tower red: alarm active |
| Q0.6 | `xHorn` | -K7 | Audible alarm (horn) |
| Q0.7 | `xSpare` | -K8 | Spare output, wired to terminals for future use |

**Analog**

| Ch. | Tag | Device | Function | Signal / range |
|---|---|---|---|---|
| AI0 | `rTankLevel` | -B1 | Suction tank level (submersible transmitter) | 4-20 mA = 0-5.0 m |
| AI1 | `rDischPressure` | -B2 | Discharge pressure transmitter | 4-20 mA = 0-10 bar |
| AI2 | `rSuctPressure` | -B3 | Suction pressure transmitter | 4-20 mA = 0-6 bar |
| AI3 | `rFlow` | -B9 | Discharge flow meter (electromagnetic) | 4-20 mA = 0-50 m3/h |
| AO0 | `rP1SpeedRef` | -U1:AI1 | Pump 1 speed reference | 0-10 V = 0-100 % of max. speed |
| AO1 | `rP2SpeedRef` | -U2:AI1 | Pump 2 speed reference | 0-10 V = 0-100 % of max. speed |

Complete lists with wire numbers: [`data/io_list.csv`](data/io_list.csv), [`data/terminal_plan.csv`](data/terminal_plan.csv),
[`data/cable_schedule.csv`](data/cable_schedule.csv), [`data/bill_of_materials.csv`](data/bill_of_materials.csv),
[`data/comms_plan.csv`](data/comms_plan.csv), [`data/dc_load_budget.csv`](data/dc_load_budget.csv).

## Key design data

| Item | Value |
|---|---|
| Supply | 400 V AC, 3~ + N + PE, 50 Hz, TN-S, assumed prospective short-circuit current <= 10 kA |
| Main disconnect | 40 A switch-disconnector, door-coupled, lockable |
| Motors | 2 x 5.5 kW, 400 V, PTC thermistor, driven by VFDs with STO |
| Control supply | 24 V DC / 10 A PSU, DC-UPS with 7 Ah battery, load budget 3.39 A (+ 1.5 A charging) = 49 % of PSU |
| Enclosure | 1000 x 800 x 300 mm, IP54, forced ventilation >= 230 m3/h for ~485 W loss |
| Safety function | SF1 emergency stop -> STO, stop category 0, target PL d / Cat. 3 |
| Networks | Ethernet 192.168.10.0/24 (PLC, HMI, gateway), Modbus RTU 19200 8E1 (2 drives, 1 meter) |

Calculations and assumptions: [`docs/design_basis.md`](docs/design_basis.md).

## Standards applied

IEC 60204-1 (electrical equipment of machines), IEC 61439-1/-2 (panel assemblies), IEC 61800-5-1/-2 (adjustable-speed drives, STO),
ISO 13849-1 (safety-related control), IEC 60947 series (switchgear), IEC 61643-11 (SPDs), IEC 61082-1 (documents),
IEC 60617 (symbols), IEC 81346-2 (reference designations), IEC 61131-3 (PLC programming), IEC 62443 (industrial cybersecurity).
Clause-by-clause mapping: [`docs/standards_compliance_matrix.md`](docs/standards_compliance_matrix.md).
US adaptation notes (NFPA 79 / UL 508A, 480 V): [`docs/us_adaptation.md`](docs/us_adaptation.md).

## Repository structure

```
.
|-- README.md
|-- CHANGELOG.md
|-- LICENSE
|-- drawings/
|   |-- dxf/SPS-01_electrical_schematic.dxf    editable CAD drawing set
|   |-- pdf/SPS-01_electrical_schematic.pdf    A3 print set (13 sheets)
|   `-- png/sheet_01.png ... sheet_13.png      previews
|-- data/                                       I/O list, terminals, cables, BOM, comms, load budget (CSV)
|-- docs/
|   |-- design_basis.md                         calculations and assumptions
|   |-- functional_description.md               operating modes, interlocks, alarms
|   |-- plc_software_interface.md               tag map and program structure for the PLC project
|   |-- standards_compliance_matrix.md          standard-to-design mapping
|   |-- iiot_and_cybersecurity.md               data architecture and security concept
|   |-- commissioning_checklist.md              FAT / SAT test plan
|   `-- us_adaptation.md                        notes for NFPA 79 / UL 508A projects
`-- tools/
    |-- project_data.py                         single source of truth (I/O, terminals, BOM, cables)
    |-- build_drawings.py                       generates DXF, PDF, PNG and CSV files
    `-- requirements.txt
```

## Rebuild the drawings

The drawings are "drawings-as-code": change the data in `tools/project_data.py` or the layout in `tools/build_drawings.py`, then:

```
pip install -r tools/requirements.txt
python tools/build_drawings.py
```

Outputs are regenerated in `drawings/` and `data/`. A GitHub Actions workflow (`.github/workflows/build-drawings.yml`)
rebuilds them on every push and uploads the result as an artifact, so the data and drawings cannot drift apart.

## Roadmap

- [x] Rev A - electrical schematic set, data lists, documentation
- [ ] PLC program (IEC 61131-3 Ladder Diagram) and HMI screens following [`docs/plc_software_interface.md`](docs/plc_software_interface.md)
- [ ] 3D panel layout and wire-length list
- [ ] Safety verification report (PFHd calculation) with selected device data
- [ ] Panel thermal verification per IEC 60890

## Limitations

This is an engineering design example. Ratings, part types and terminal names are vendor-neutral and must be confirmed
against the selected devices, the site short-circuit level and local regulations. Clause references should be checked against
your licensed copies of the standards. The design is not a certified product.

## Author

**Muhammad Zaib** - Electrical and Electronics Engineer, Istanbul.
Open to PLC / automation / panel-design projects. Add your GitHub, LinkedIn or e-mail link here.

## License

MIT License - see [`LICENSE`](LICENSE).
