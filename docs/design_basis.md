# Design basis and calculations - SPS-01

Document no. MZ-SPS-001 - Rev A - 7 November 2026 - Muhammad Zaib

All values are design-stage assumptions for a vendor-neutral panel. Replace them with data from the selected devices.

## 1. Supply and loads

| Item | Value |
|---|---|
| Supply | 400 V AC, 3~ + N + PE, 50 Hz, TN-S |
| Prospective short-circuit current at the panel | <= 10 kA (assumed, to be confirmed on site) |
| Motors | 2 x 5.5 kW, 400 V, about 11 A each at full load |
| Drive input current (typical, 5.5 kW class) | about 13 A per drive |
| Control and auxiliary load on L1 | about 1.5 A (PSU, fan) |

**Phase current at full duty:** 2 x 13 A = 26 A balanced three-phase, plus about 1.5 A single-phase on L1 -> about 27.5 A on L1.
Main switch-disconnector -Q0 rated 40 A (reserve about 45 %). The upstream protective device (customer side) must protect the
10 mm2 incoming cable (max. 40-50 A depending on installation method).

## 2. Protective devices and conductors

| Ref. | Device | Protects | Conductor (Cu) | Check |
|---|---|---|---|---|
| -Q0 | Switch-disconnector 3P+N 40 A | Incoming supply | 10 mm2 | 10 mm2 PVC, method B2/C carries about 50-57 A (IEC 60364-5-52) -> >= 40 A |
| -Q6 | MCB 4P C20 A | SPD | 6 mm2 | SPD manufacturer back-up value |
| -Q1, -Q2 | MCB 3P C16 A | Drive feeders | 2.5 mm2 | 2.5 mm2 carries about 21-24 A -> >= 16 A; drive input current about 13 A |
| -Q3 | MCB 1P+N C6 A | 24 V PSU | 1.5 mm2 | PSU input about 0.6 A at 230 V |
| -Q4 | RCBO 1P+N B10 A, 30 mA | Service socket | 1.5 mm2 | Additional protection for sockets |
| -Q5 | MCB 1P+N C2 A | Fan | 1.5 mm2 | Fan current below 0.5 A |

Drive feeder protection must also follow the drive manufacturer's recommendation (fuse or breaker type and short-circuit rating).
Motor overload protection is provided by the drive electronic thermal model and the motor PTC thermistor (IEC 60204-1 cl. 7.3).

## 3. 24 V DC budget

| Load | Branch | Current (A) |
|---|---|---|
| PLC CPU -A1 + analog module -A2 | F1 | 0.60 |
| Digital input field devices (16 x ~10 mA) | F1 | 0.16 |
| Analog transmitter loops (4 x 20 mA) | F2 | 0.08 |
| Interposing relay coils -K1..-K8 | F3 | 0.20 |
| Inlet solenoid valve -Y1 (12 W) | F3 | 0.50 |
| Signal tower and horn -H1..-H3 | F3 | 0.35 |
| Safety relay -K10 | F4 | 0.15 |
| HMI -A3 | F5 | 0.60 |
| Ethernet switch -N1 | F5 | 0.25 |
| IIoT gateway -A4 | F5 | 0.50 |
| **Subtotal** | | **3.39** |
| UPS battery charging (max.) | | 1.50 |
| **Total** | | **4.89 (49 % of the 10 A PSU)** |

| Branch | Protection | Wire no. | Load on branch |
|---|---|---|---|
| -F1 | 2 A | 211 | 0.76 A (PLC, I/O, analog module) |
| -F2 | 2 A | 212 | 0.08 A (Analog loop supply) |
| -F3 | 4 A | 213 | 1.05 A (Relay outputs, valve, beacons) |
| -F4 | 2 A | 214 | 0.15 A (Safety relay) |
| -F5 | 4 A | 215 | 1.35 A (Network: switch, HMI, gateway) |

**Selectivity note:** a 10 A PSU may not deliver the current needed to trip a C-curve MCB quickly on a short circuit.
Use electronic DC circuit protectors or verify the PSU short-circuit characteristic and cable length so each branch protector
trips before the PSU voltage collapses. The UPS module must be rated for the same check.

## 4. Thermal design (enclosure 1000 x 800 x 300 mm)

| Source | Loss (W) |
|---|---|
| 2 x VFD 5.5 kW (about 3.5 % of rated power each) | 390 |
| PSU 24 V / 10 A (about 118 W output, 92 % efficiency) | 15 |
| DC-UPS | 10 |
| PLC, analog module, HMI, switch, gateway | 35 |
| Relays, safety relay | 10 |
| Breakers, terminals, wiring, meter | 25 |
| **Total** | **485** |

Target: internal temperature <= 45 deg C at 35 deg C ambient (delta T = 10 K).

- Passive dissipation (k about 5.5 W/m2K): required surface = 485 / (5.5 x 10) = about 8.8 m2 - far more than the enclosure surface -> forced ventilation required.
- Air flow: V = 3.1 x P / delta T = 3.1 x 485 / 10 = about 150 m3/h; with a 1.5 factor for filter pressure drop -> **>= 230 m3/h fan with filter**, controlled by thermostat -B6; alarm thermostat -B5 reports over-temperature to the PLC.
- IP54 requires a filter fan with exhaust filter on the door or side wall; a final verification per IEC 60890 is part of the roadmap.

## 5. EMC and wiring practice

- Motor cables: shielded VFD cable 4G2.5 mm2, 360 deg bonding at drive and motor glands, separated from signal wiring (>= 200 mm or in separate ducts).
- Analog cables: shielded twisted pairs, shield bonded to PE at the cabinet end only.
- RS-485: shielded twisted pair with 120 ohm characteristic impedance, daisy-chain topology, termination at both ends, bias at the master.
- AC and DC circuits in separate ducts where possible; crossings at 90 deg.
- 24 V PELV: 0 V bonded to PE at one point only.

## 6. Safety function SF1

| Item | Value |
|---|---|
| Function | Emergency stop -> removal of drive torque (STO) |
| Stop category | 0 (IEC 60204-1 cl. 9.2.2) |
| Architecture | Dual-channel input (2 NC), safety relay with 2 safe outputs feeding both STO channels of both drives |
| Reset | Manual, monitored (-S2) |
| Target | PL d, Category 3 (ISO 13849-1) |
| Open item | PFHd / MTTFd calculation with selected device data (see roadmap) |

The safety function is independent of the PLC; the PLC only receives a feedback signal (`xSafetyOk`).

## 7. Assumptions to confirm before manufacture

1. Prospective short-circuit current and SCCR of the assembly.
2. Drive input currents, recommended fuses and STO ratings of the chosen model.
3. Terminal designations of the selected PLC, analog module and safety relay.
4. Installation method and ambient temperature for cable derating.
5. Site cybersecurity policy and connectivity (LTE coverage or wired WAN).
