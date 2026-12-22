# IIoT architecture and cybersecurity - SPS-01

## 1. Goals
- Remote visibility of the station (levels, pressure, flow, pump state, energy, alarms).
- Predictive maintenance data (drive current, run hours, vibration-ready via spare I/O).
- No reduction of safety or local control capability if the network fails.

## 2. Architecture
```
 PLC -A1 --OPC UA--> Gateway -A4 --MQTT over TLS (outbound only)--> Cloud broker --> Dashboards / SCADA / alarms
   |  Modbus RTU
 Drives U1, U2, Meter PM1
```
- PLC is the single data source; the gateway never writes process outputs unless a controlled write list is configured and agreed.
- Store-and-forward on the gateway buffers data during connectivity loss.
- Time source: NTP on the gateway; PLC clock synchronised from the gateway.

## 3. Suggested MQTT topic structure
`site/<site-id>/sps01/<group>/<tag>` - JSON payload `{"v": 6.02, "u": "bar", "q": "good", "t": "2026-11-07T10:15:00Z"}`

| Group | Examples |
|---|---|
| process | `rTankLevel`, `rDischPressure`, `rSuctPressure`, `rFlow` |
| pump1, pump2 | `state`, `speedPct`, `current`, `runHours`, `fault` |
| energy | `power_kW`, `energy_kWh`, `specific_kWh_m3` |
| alarm | `id`, `class`, `active`, `ack`, `timestamp` |
| status | `mode`, `doorClosed`, `upsOnBattery`, `cabinetTempOk` |

## 4. Security concept (IEC 62443 oriented)
| Measure | Detail |
|---|---|
| Zones and conduits | OT zone (PLC, HMI, drives, meter) separated from internet by the gateway firewall (single conduit) |
| Outbound-only | No inbound port forwarding; cloud connection initiated by the gateway with TLS 1.2+ and certificates |
| Remote access | Only via VPN with individual accounts and multi-factor authentication |
| Hardening | Change default passwords, disable unused services/ports on PLC, HMI, switch and gateway; firmware update policy |
| Least privilege | Read-only cloud account for dashboards; separate engineering account for programming |
| Physical | Lockable enclosure, door switch alarm, unused switch ports disabled or blocked, service port -XS2 only on request |
| Logging | Gateway and PLC log connections and configuration changes; time-synchronised |
| Safety independence | Emergency stop and STO are hard-wired and cannot be influenced by any network function |
| Backup | Offline copy of PLC project, HMI project, gateway configuration; documented restore procedure |

## 5. Network plan
See `data/comms_plan.csv` and sheet 10: 192.168.10.0/24 on the OT LAN, gateway 192.168.10.1, PLC .10, HMI .20, service .99.
