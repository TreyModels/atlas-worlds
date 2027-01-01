# Rounds at a glance (synthetic; calibration against patterns known in advance)

Comparable = the five statistics measured the same way in real data and simulation. All = all eight.

| Round | What changed | Sims | Comparable: ABC weights | Misfit | ABC self-test | All eight: weights | Misfit | Self-test |
|---|---|---:|---|---:|---:|---|---:|---:|
| v8b | 5 rules; national case totals (cloud run) | 19832 | {'null': 0.13, 'bus_threat': 0.02, 'bus_delivery': 0.77, 'paranoid': 0.04, 'stalin': 0.05} | 0.74 | None | {'null': 0.22, 'bus_threat': 0.11, 'bus_delivery': 0.45, 'paranoid': 0.03, 'stalin': 0.19} | 0.99 | 0.64 |
| v9 | + Mao rule, shielded bus, economic fundamentals, leader age | 6942 | {'null': 0.04, 'bus_threat': 0.04, 'bus_shield': 0.03, 'mao': 0.25, 'bus_delivery': 0.59, 'paranoid': 0.03, 'stalin': 0.01} | 0.61 | 0.49 | {'null': 0.14, 'bus_threat': 0.1, 'bus_shield': 0.07, 'mao': 0.14, 'bus_delivery': 0.28, 'paranoid': 0.03, 'stalin': 0.23} | 0.99 | 0.58 |
| v10 | + detection-capacity rival | 7930 | {'bus_threat': 0.01, 'bus_shield': 0.01, 'mao': 0.09, 'bus_delivery': 0.15, 'capacity': 0.73} | 0.36 | 0.54 | {'null': 0.13, 'bus_threat': 0.1, 'bus_shield': 0.09, 'mao': 0.11, 'bus_delivery': 0.19, 'paranoid': 0.03, 'stalin': 0.2, 'capacity': 0.15} | 1.0 | 0.55 |
| v11 | timing measured on senior filings | 15860 | {'null': 0.04, 'bus_threat': 0.01, 'mao': 0.02, 'bus_delivery': 0.13, 'paranoid': 0.01, 'stalin': 0.01, 'capacity': 0.78} | 0.9 | 0.43 | {'null': 0.08, 'bus_threat': 0.03, 'bus_shield': 0.08, 'mao': 0.09, 'bus_delivery': 0.13, 'paranoid': 0.01, 'stalin': 0.09, 'capacity': 0.51} | 1.0 | 0.49 |
| v12 | + backlog of former officials | 15850 | {'null': 0.06, 'bus_threat': 0.01, 'bus_shield': 0.01, 'mao': 0.05, 'bus_delivery': 0.1, 'capacity': 0.78} | 0.98 | 0.43 | {'null': 0.03, 'bus_threat': 0.07, 'bus_shield': 0.12, 'mao': 0.26, 'bus_delivery': 0.13, 'stalin': 0.03, 'capacity': 0.37} | 1.0 | 0.48 |
| v13 | + trust-collapse rule, CCDI knowledge/manpower | 17847 | {'null': 0.05, 'bus_threat': 0.01, 'bus_shield': 0.01, 'mao': 0.04, 'bus_delivery': 0.09, 'stalin': 0.01, 'capacity': 0.65, 'bus_trust': 0.15} | 0.97 | 0.4 | {'null': 0.02, 'bus_threat': 0.04, 'bus_shield': 0.05, 'mao': 0.22, 'bus_delivery': 0.11, 'stalin': 0.03, 'capacity': 0.33, 'bus_trust': 0.2} | 1.0 | 0.48 |

Chance level for the self-test is 1 / number of rules (0.20 to 0.11). Weights below 0.01 omitted.
