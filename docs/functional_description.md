# Functional description - SPS-01

## 1. Purpose
Two parallel booster pumps (-M1, -M2, 5.5 kW each, driven by -U1/-U2) supply water from a suction tank and keep a constant
discharge pressure. The PLC (-A1) provides duty/standby control, protection, alarming, energy monitoring and cloud connectivity.

## 2. Operating modes (selector -S1)
| Position | Inputs | Behaviour |
|---|---|---|
| OFF | neither `xSelAuto` nor `xSelManual` | Pumps stopped, alarms still active |
| MANUAL | `xSelManual` | -S4 / -S5 start pump 1 / 2 at a fixed manual speed, -S6 stops (stop is NC, fail-safe) |
| AUTO | `xSelAuto` | Pressure control with duty/standby alternation |

Both inputs active at the same time is treated as a selector fault (station stops, alarm).

## 3. Automatic pressure control
1. Pressure setpoint (suggested 6.0 bar) is held by a PID loop on `rDischPressure`; the output is the speed reference `rP1SpeedRef` / `rP2SpeedRef` (0-10 V).
2. The lead pump changes at every start (equal run time); if it fails, the standby pump takes over.
3. Lag pump start: pressure below setpoint - 0.5 bar with the lead pump at maximum speed for 10 s. Lag pump stop: lead pump below 40 % speed for 60 s.
4. Pump start/stop uses `xPump1Run` / `xPump2Run` (hard-wired to the drive RUN input); speed through the analog output.
5. Make-up valve `xInletValve` opens when tank level is below the low setpoint and closes at the high setpoint or on high-high.

## 4. Protections and interlocks
| Condition | Source | Action |
|---|---|---|
| Emergency stop | -S0 -> -K10 | STO on both drives (hardware), PLC alarm via `xSafetyOk` |
| Dry-run protection | `xLvlLowLowOk` = FALSE or `rTankLevel` < 0.5 m | Stop both pumps, alarm, auto-restart when level above 1.0 m (delay 30 s) |
| Overflow | `xLvlHighHighOk` = FALSE | Close inlet valve, alarm |
| Drive fault | `xVfd1Ok` / `xVfd2Ok` = FALSE | Stop that pump, start standby, alarm; reset via `xVfdReset` after acknowledge |
| Motor over-temperature | PTC via drive | Drive trips (fault relay) |
| No flow with pump running | `rFlow` < 1 m3/h for 15 s | Stop pump, alarm |
| Door open | `xDoorClosed` = FALSE | Warning only (no stop) |
| Surge protector failed | `xSpdOk` = FALSE | Warning |
| PSU / UPS | `xPsuDcOk`, `xUpsMainsOk` | UPS on battery -> warning, orderly data save; PSU fault -> alarm |
| Cabinet temperature | `xCabTempOk` = FALSE | Alarm; stop pumps after 5 min |
| Analog loop wire break | current < 3.6 mA | Sensor fault alarm, fallback to safe state |

## 5. Alarms and signalling
- Signal tower: green (`xBeaconGrn`) = at least one pump running; red (`xBeaconRed`) = active alarm; horn (`xHorn`) sounds on new alarm, silenced with `xAckPb`.
- Alarm classes: *Critical* (stop pumps), *Warning* (continue), *Info*.
- Alarms are time-stamped, latched until acknowledged, and sent to the cloud.

## 6. Energy and condition monitoring
Meter -PM1 supplies voltage, current, power and energy by Modbus RTU. The PLC stores kWh per day and calculates specific energy (kWh/m3) from the flow signal.
Drive diagnostics (current, frequency, fault code, run hours) are read over Modbus RTU.

## 7. Spare capacity
Output `xSpare` (-K8) is wired to terminals -X2:5 / -X2:10 for future use (e.g. chlorine dosing pump, additional valve).
