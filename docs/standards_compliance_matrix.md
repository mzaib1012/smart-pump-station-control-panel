# Standards compliance matrix - SPS-01

Mapping of design features to the main standards. Clause numbers refer to IEC 60204-1:2016 and are given as orientation;
verify against your licensed copy. "Design" = addressed in the drawings, "Builder" = to be completed by the panel builder, "Test" = proven in commissioning.

| Requirement (topic) | Standard / clause | How it is addressed | Status |
|---|---|---|---|
| Supply disconnecting device | IEC 60204-1 cl. 5.3 | -Q0 switch-disconnector, door-coupled, lockable | Design |
| Incoming terminals and PE terminal | IEC 60204-1 cl. 5.1, 5.2 | -X0 (L1, L2, L3, N, PE) | Design |
| Protection against electric shock | IEC 60204-1 cl. 6 | IP54 enclosure, PELV control circuits, RCBO on socket | Design / Builder |
| Overcurrent protection | IEC 60204-1 cl. 7.2 | -Q1..-Q6, -F1..-F5 | Design |
| Motor overload / over-temperature | IEC 60204-1 cl. 7.3 | Drive thermal model and PTC input | Design |
| Surge / overvoltage protection | IEC 60204-1 cl. 7.9 | SPD type 2 -F0 with back-up -Q6 | Design |
| Protective bonding | IEC 60204-1 cl. 8 | PE bar, PE to all metallic parts, shields | Design / Test |
| Control circuits | IEC 60204-1 cl. 9.1 | 24 V DC PELV from isolating PSU | Design |
| Stop functions | IEC 60204-1 cl. 9.2.2 | Stop category 0 via STO | Design |
| Operator devices and colours | IEC 60204-1 cl. 10.2 | Red stop (NC), blue reset, black start | Design |
| Emergency stop | IEC 60204-1 cl. 10.7, IEC 60947-5-5 | -S0 mushroom, 2 NC, twist release | Design |
| Enclosure and location | IEC 60204-1 cl. 11, IEC 61439 | IP54, filter fan, layout sheet 13 | Design / Builder |
| Conductors and cables | IEC 60204-1 cl. 12 | Sizes in sheet 3 schedule and cable schedule | Design |
| Wiring practices and identification | IEC 60204-1 cl. 13 | Colours, wire numbers, terminals | Design |
| Motors | IEC 60204-1 cl. 14 | Shielded VFD cable, PTC | Design |
| Reference designations | IEC 60204-1 cl. 16.4, IEC 81346-2 | Letter codes on all sheets | Design |
| Technical documentation | IEC 60204-1 cl. 17, IEC 61082-1 | Drawings, lists, BOM, description | Design |
| Verification | IEC 60204-1 cl. 18 | `commissioning_checklist.md` | Test |
| Safety-related control | ISO 13849-1 | SF1 target PL d, Cat. 3 | Design / open calculation |
| Drive safety (STO) | IEC 61800-5-2 | Both STO channels from safety relay | Design |
| Drive installation and EMC | IEC 61800-5-1, IEC 61800-3 | EMC filter, shielded cables, bonding | Design / Builder |
| Assembly verification | IEC 61439-1/-2 | Temperature rise, short-circuit, dielectric | Builder |
| PLC programming | IEC 61131-3 | Ladder Diagram, tag naming | Next phase |
| Industrial cybersecurity | IEC 62443-3-2 | Zones, conduits, outbound-only cloud link | Design |
