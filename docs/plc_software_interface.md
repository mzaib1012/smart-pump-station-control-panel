# PLC software interface - SPS-01

This document links the hardware (schematic) to the PLC program (IEC 61131-3 Ladder Diagram) and HMI that belong to the next project phase.
Tag names are identical to `data/io_list.csv`. Suggested naming: prefix `x` = BOOL, `r` = REAL, `i` = INT, `t` = TIME.

## 1. Hardware tag map

### Digital inputs
| Address | Tag | Notes |
|---|---|---|
| %IX0.0 (I0.0) | `xSafetyOk` | Safety relay K10 enabled (aux contact, closed = E-stop circuit healthy) |
| %IX0.1 (I0.1) | `xAckPb` | Alarm acknowledge pushbutton (door) |
| %IX0.2 (I0.2) | `xSelAuto` | Mode selector, position AUTO |
| %IX0.3 (I0.3) | `xSelManual` | Mode selector, position MANUAL |
| %IX0.4 (I0.4) | `xP1StartPb` | Pump 1 manual start pushbutton (door) |
| %IX0.5 (I0.5) | `xP2StartPb` | Pump 2 manual start pushbutton (door) |
| %IX0.6 (I0.6) | `xStopPbNc` | Stop pushbutton, normally closed (fail-safe, door) |
| %IX0.7 (I0.7) | `xVfd1Ok` | Drive 1 relay output, closed = drive healthy |
| %IX1.0 (I1.0) | `xVfd2Ok` | Drive 2 relay output, closed = drive healthy |
| %IX1.1 (I1.1) | `xLvlLowLowOk` | Low-low level float switch, closed = water above dry-run level |
| %IX1.2 (I1.2) | `xLvlHighHighOk` | High-high level float switch, closed = below overflow level |
| %IX1.3 (I1.3) | `xDoorClosed` | Cabinet door position switch, closed = door closed |
| %IX1.4 (I1.4) | `xSpdOk` | SPD status contact, closed = protection intact |
| %IX1.5 (I1.5) | `xPsuDcOk` | 24 V supply DC-OK contact |
| %IX1.6 (I1.6) | `xUpsMainsOk` | DC-UPS contact, closed = mains present (open = on battery) |
| %IX1.7 (I1.7) | `xCabTempOk` | Cabinet over-temperature thermostat, closed = temperature OK |

### Digital outputs
| Address | Tag | Notes |
|---|---|---|
| Q0.0 | `xPump1Run` | Pump 1 RUN command to drive 1 |
| Q0.1 | `xPump2Run` | Pump 2 RUN command to drive 2 |
| Q0.2 | `xVfdReset` | Fault reset command to drives 1 and 2 |
| Q0.3 | `xInletValve` | Make-up (inlet) solenoid valve 24 V DC |
| Q0.4 | `xBeaconGrn` | Signal tower green: station running |
| Q0.5 | `xBeaconRed` | Signal tower red: alarm active |
| Q0.6 | `xHorn` | Audible alarm (horn) |
| Q0.7 | `xSpare` | Spare output, wired to terminals for future use |

### Analog
| Channel | Tag | Scaling |
|---|---|---|
| AI0 | `rTankLevel` | 4-20 mA = 0-5.0 m |
| AI1 | `rDischPressure` | 4-20 mA = 0-10 bar |
| AI2 | `rSuctPressure` | 4-20 mA = 0-6 bar |
| AI3 | `rFlow` | 4-20 mA = 0-50 m3/h |
| AO0 | `rP1SpeedRef` | 0-10 V = 0-100 % of max. speed |
| AO1 | `rP2SpeedRef` | 0-10 V = 0-100 % of max. speed |

## 2. Suggested program structure

| Block | Language | Purpose |
|---|---|---|
| `GVL_IO` | variable list | Physical I/O tags above (one place only) |
| `GVL_Cmd` / `GVL_Sts` | variable list | HMI commands and status, setpoints |
| `PLC_PRG` | Ladder | Calls the sections below in a fixed order |
| Sec_Inputs | Ladder | Debounce, fail-safe conversion, selector validation |
| Sec_Mode | Ladder | OFF / MANUAL / AUTO state logic |
| Sec_Protection | Ladder | Dry-run, overflow, drive fault, no-flow interlocks |
| Sec_Pumps | Ladder | Duty/standby, lag start/stop, run commands |
| Sec_Analog | Ladder / function block | Scaling, wire-break detection, PID |
| Sec_Alarms | Ladder | Latching, acknowledge, horn, beacon |
| Sec_Comms | function blocks | Modbus RTU master (drives, meter), OPC UA/MQTT data set |

## 3. Scaling
- 4-20 mA input: `value = (mA - 4) / 16 x (max - min) + min`; < 3.6 mA or > 21 mA -> sensor fault.
- Speed reference: `rPxSpeedRef` 0-100 % -> 0-10 V output.

## 4. Communication parameters
RS-485 Modbus RTU master on COM1: 19200 baud, 8E1; IDs: U1 = 1, U2 = 2, PM1 = 3. Register maps are device-specific and must be taken from the selected drive and meter manuals.

## 5. HMI screens (suggested)
Overview (levels, pressure, pumps), Pump detail (speed, current, hours), Trends, Alarms, Energy, Settings (password-protected), Diagnostics (I/O and comms status).
