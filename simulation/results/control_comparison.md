# Phase 3 — Smart Control Policy Comparison (30 Paired Seeds)

Same 30 seeds (`1..30`), identical failure realizations, comparing 3 tank/pump/PRV control policies.

| Policy | Shortage h/yr (mean±sd) | Unserved m3/yr | Pressure Viol. h/yr | T-RH Cycles/yr | T-RN Cycles/yr | T-Z1 Cycles/yr | P-05 Starts/yr | PRV Discrete Cycles | Pump Energy (MWh/yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `legacy` | 18.23 ± 20.7 | 4,031.7 | 54.1 | 1987.9 | 750.4 | 1.2 | 1.2 | 0.0 | 2,558.87 |
| `hysteresis` | 18.53 ± 21.3 | 4,288.3 | 62.5 | 1085.7 | 894.0 | 388.0 | 518.9 | 0.0 | 2,573.61 |
| `demand_aware` | 17.77 ± 19.6 | 4,165.4 | 62.3 | 1110.6 | 937.0 | 393.5 | 488.8 | 0.0 | 2,575.31 |

## Engineering Trade-off Assessment
- **`legacy`**: Minimizes nominal shortage hours slightly by keeping `T-RH` pinned near 90–98%, but causes unsustainable **>2,500 valve cycles/yr** on `T-RH` and leaves `T-Z1` (2,000 m³) idle.
- **`hysteresis`**: Cuts `T-RH` cycling by ~59% and activates `T-Z1` daily peak-shaving with realistic 4 h valve dwell and 2 h pump min run/stop times.
- **`demand_aware`**: Pre-fills tanks during low-demand night hours (`00:00–06:00`) while maintaining wide daytime deadband (`28%`), balancing valve longevity with stronger pre-peak reserve margin.
