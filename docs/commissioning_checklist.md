# Commissioning checklist (FAT / SAT) - SPS-01

Project: Smart Booster Pump Station - Control Panel - Doc. MZ-SPS-001 Rev A
Tested by: ______________   Date: ______________   Witness: ______________

Measured values and results must be recorded. Test methods follow IEC 60204-1 cl. 18 (verify limits against your licensed copy).

## A. Visual and mechanical
- [ ] Enclosure, mounting plate and components match sheet 13 and the BOM
- [ ] Door-coupled main switch operates; padlock facility works
- [ ] Wire and terminal markers match drawings; ferrules fitted; no exposed conductors
- [ ] Shielded cables terminated with 360 deg EMC glands; shields grounded as drawn
- [ ] Warning signs and device labels fitted (IEC 60204-1 cl. 16)
- [ ] Ventilation fan and filter fitted, direction of airflow correct

## B. Protective bonding and insulation (power off)
- [ ] Continuity of PE conductors to all exposed conductive parts: ______ ohm / ______ mV (record)
- [ ] Insulation resistance of power circuits to PE at 500 V DC >= 1 megohm: L-PE ______  N-PE ______
- [ ] 24 V DC circuits not tested at 500 V (electronics disconnected); 0 V-PE link verified
- [ ] Voltage test performed or waived per standard and documented
- [ ] Phase sequence verified at -Q0 and at drive outputs

## C. Power-up sequence
- [ ] -Q3 on: PSU output 24.0 V +/- 0.5 V: ______ V; DC-OK contact closes
- [ ] UPS: battery connected, switch-over test (mains off -> no PLC reset), alarm contact verified
- [ ] Branch protectors -F1..-F5 on; voltages at rails 211-215 measured
- [ ] -Q1/-Q2 on: drives powered, no faults

## D. Safety function SF1
- [ ] E-stop pressed: -K10 contacts open, both STO channels de-energised, drives cannot start
- [ ] Each channel tested individually (disconnect X6:1/2 and X6:3/4 one at a time): relay does not reset
- [ ] Reset only possible with E-stop released and -S2 pressed (monitored start)
- [ ] Feedback `xSafetyOk` (I0.0) correct in all states
- [ ] Stopping time of both pumps recorded: ______ s

## E. I/O checks
- [ ] All 16 digital inputs actuated and verified in PLC (see `data/io_list.csv`)
- [ ] All 8 digital outputs forced; relay and load operate; diode orientation checked
- [ ] Analog inputs: injected 4 / 12 / 20 mA -> 0 / 50 / 100 % ; wire break (0 mA) detected
- [ ] Analog outputs: 0 / 5 / 10 V verified at drive terminals AI1 / AGND
- [ ] Drive parameters recorded (motor data, ramps, limits, STO, fault relay)

## F. Functional tests
- [ ] MANUAL: start/stop of each pump; stop button NC fail-safe (wire removed -> stop)
- [ ] AUTO: pressure control, lag pump start/stop, duty/standby alternation
- [ ] Dry-run protection, overflow protection, no-flow detection
- [ ] Drive fault, reset sequence, standby takeover
- [ ] Cabinet over-temperature and door-open alarms
- [ ] Alarm acknowledge, horn, beacon logic

## G. Communication and security
- [ ] Modbus RTU: IDs 1, 2, 3 answering; no CRC errors in 1 h; termination checked (about 60 ohm across A-B)
- [ ] Ethernet links and IP addresses as per plan; unused ports disabled
- [ ] MQTT data reaches the broker over TLS; outbound-only verified (port scan from outside)
- [ ] VPN access tested; default passwords changed; backups stored

## H. Documentation and handover
- [ ] As-built drawings updated and signed
- [ ] Test records, parameter lists, program and HMI backups handed over
- [ ] Operating and maintenance instructions delivered
- [ ] Customer acceptance signature: ______________
