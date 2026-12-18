# Phase 3 — Smart Control Policy Comparison (30 Paired Seeds)

Same 30 seeds (`1..30`), identical failure realizations, comparing 3 tank/pump/PRV control policies.

| Policy | Shortage h/yr (mean±sd) | Unserved m3/yr | Pressure Viol. h/yr | T-RH Cycles/yr | T-RN Cycles/yr | T-Z1 Cycles/yr | P-05 Starts/yr | PRV Discrete Cycles | Pump Energy (MWh/yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `legacy` | 11.50 ± 10.0 | 1,815.9 | 21.3 | 1821.9 | 740.7 | 1.7 | 1.7 | 0.0 | 2,549.25 |
| `hysteresis` | 11.50 ± 9.7 | 2,001.1 | 24.0 | 1084.1 | 847.2 | 385.9 | 510.8 | 0.0 | 2,568.70 |
| `demand_aware` | 11.43 ± 9.8 | 2,115.1 | 26.2 | 1088.6 | 841.9 | 394.1 | 486.7 | 0.0 | 2,567.70 |

## Engineering Trade-off Assessment
- **`legacy`**: Keeps `T-RH` pinned near 90–98%, causing **1,821.9 valve cycles/yr** on `T-RH` and leaving `T-Z1` (2,000 m³) idle.
- **`hysteresis`**: Cuts `T-RH` cycling by **40.5%** (1,821.9 → 1,084.1/yr) and activates `T-Z1` daily peak-shaving with realistic 4 h valve dwell and 2 h pump min run/stop times.
- **`demand_aware`**: Cuts `T-RH` cycling by **40.2%** (1,821.9 → 1,088.6/yr) while pre-filling tanks during off-peak night hours (`00:00–06:00`) with a wide 28% daytime deadband.
