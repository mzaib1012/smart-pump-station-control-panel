# Adapting SPS-01 to US projects (NFPA 79 / UL 508A)

The design is written to IEC. For North American customers the same concept is used with these changes.
This is guidance only; a listed assembly requires a UL 508A (or equivalent) certified panel shop.

| Topic | IEC version (this repository) | US adaptation |
|---|---|---|
| Supply | 400 V, 3~, 50 Hz | 480 V (or 208/240 V), 3~, 60 Hz; check drive and motor ratings |
| Governing standard | IEC 60204-1 | NFPA 79 (industrial machinery), NEC Article 409, UL 508A (industrial control panels) |
| Components | IEC 60947 / 60898 | UL-listed or recognised: UL 489 breakers, UL 248 fuses, UL 508 switches, Type 2 SPD per UL 1449 |
| Short-circuit rating | Assumed 10 kA at the panel | SCCR label required on the panel; derived from lowest-rated component |
| Conductors | mm2, IEC colours | AWG, THHN/MTW; NFPA 79 colour code (black power, red AC control, blue DC control, green/yellow PE) |
| Control voltage | 24 V DC PELV | 24 V DC Class 2 supply where applicable (limits 100 VA) |
| Disconnect | Door-coupled switch-disconnector | Disconnect with door interlock and flange-mounted handle, lockable (NFPA 79 cl. 5.3) |
| Emergency stop | IEC 60204-1 cl. 10.7 | NFPA 79 cl. 10.7, red mushroom on yellow background |
| Documentation | IEC 61082 sheets | One-line and schematic drawings, BOM, nameplate and SCCR calculation |
| Terminals and marking | IEC 81346 designations | Wire numbers retained; device tags often simplified (e.g. CR1, MS1) |

Mechanical enclosure rating: IP54 corresponds approximately to NEMA 12 for indoor dust/drip (not an exact equivalence).
