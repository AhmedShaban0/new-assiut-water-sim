# New Assiut Water Network - Stochastic Simulation & Hydraulic Report

Model and results for the **v27** design (`design/design_v27-final.json`) migrated to the **63 official city areas** and **11 physical feeders** (`FEED-01`..`FEED-11`). Every number below is generated directly from `results/results.json`, `results/epanet_comparison.md`, and `results/agent_comparison.md`.

## 1. Model Architecture

* **SimPy discrete-event model, one simulated year, 1-hour steps, 720 h warm-up.** 30 replications for headline Monte Carlo, 30 paired seeds for attribution and agent comparisons.
* **Single city division**: **63 official areas** (`web/src/data/real_areas.json`, synced into `design/design_v27-final.json` and `design/area_feeder_zone_mapping.csv`) mapped to **11 physical feeders** (`FEED-01`..`FEED-11`) and **3 pressure zones** (HGL 124 / 136 / 148 m). Totals preserved exactly: **85,344 people**, **221.28 L/s** (221.3 L/s) mean demand, **517.77 L/s** (517.7 L/s) peak-hour demand.
* **Tanks**: 5 active daily-cycling tanks (**14,000 m3** = T-G1+T-G2 6,000, T-RN 3,000, T-RH 3,000, T-Z1 2,000 with peak-shaving dispatch) plus 2 physically isolated emergency tanks (**1,750 m3** = T-E1 1,000 at TWL 97 m < 124 m HGL, T-RE 750 at TWL 91 m with no booster) = **15,750 m3** installed nominal.
* **Stochastic events**: pipe breaks on 16 segments (5 trunks + 11 feeders; mean 3.50 breaks/yr, 24.4 h/yr repair time) served by 2 crews; per-unit pump failures (MTTF 4000 h, MTTR 8 h); plant equipment outages (MTBF 1500 h, MTTR 5 h).
* **Real Hydraulics (Phase 9)**: full WNTR/EPANET 2.2 Pressure-Driven Demand (PDD) model on all 63 areas (`simulation/epanet/new_assiut_63areas.inp`), converging over 24 h (`19,118.7 / 19,118.6 m3`, 100.00% delivered) and coupled to SimPy pipe breaks (`results/epanet_comparison.md`).
* **Depressurized pressure floor (Phase 7)**: isolated or empty-tank hours report `0.00 bar` (atmospheric floor, zero `-1.0 bar` sentinels), tracked separately from `min_operating_pressure`.

### Tank & Valve Control (Phase 5 & Phase 6)

Reservoir inlet valves use a (Q,R) hysteresis rule with a declared minimum **25% deadband** and minimum **4 h open / 4 h close dwell time** (plus **2 h min run/stop** for fill pump P-05). All 5 PRVs modulate continuously (0 discrete on/off cycles/yr).

| Reservoir | Mean Demand (L/s) | Lead Time (h) | R Analytic (m3) | R Operating (m3) | Deadband Q (m3) | Cycles/yr |
|---|---:|---:|---:|---:|---:|---:|
| T-RN | 65.4 | 6 | 1938 | 1938 | 1002 | 894.0 |
| T-RH | 92.3 | 6 | 2666 | 2190 | 750 | 1085.7 |
| T-Z1 | 63.7 | 8 | 2346 | 1460 | 500 | 388.0 |

## 2. Headline Results - 30 Simulated Years (Agents OFF, 63-Area Model)

| Metric | Mean | SD | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| Hours of shortage per year | 18.5 | 21.3 | 10.0 | 0.0 | 92.0 |
| Unserved volume per year (m3) | 4288.3 | 6066.8 | 1301.7 | 0.0 | 23573.1 |
| Pipe breaks per year | 3.5 | 1.8 | 3.0 | 1.0 | 7.0 |
| Hours with a break under repair | 24.4 | 18.6 | 19.6 | 2.3 | 80.8 |
| Plant outage hours per year | 29.4 | 19.9 | 27.0 | 0.7 | 76.3 |

A shortage hour is an hour in which at least one area receives less than 99% of its demand (0.21% of 262,800 simulated hours).

### Per Physical Feeder (11 Feeders Serving 63 Real Areas)

| Feeder | Zone | Areas | Pop | Shortage h/yr | Unserved m3/yr | h/yr < 1.5 bar | Min Op Pressure (bar) | Events/yr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FEED-01 | Z1 | 5 | 5,641 | 8.9 | 340 | 9.2 | 0.14 | 1.50 |
| FEED-02 | Z1 | 9 | 3,055 | 5.3 | 138 | 5.4 | 0.23 | 1.10 |
| FEED-03 | Z1 | 14 | 11,654 | 5.5 | 521 | 7.3 | 0.14 | 1.13 |
| FEED-04 | Z2 | 4 | 7,736 | 7.7 | 608 | 6.8 | 2.79 | 1.23 |
| FEED-05 | Z2 | 10 | 8,863 | 4.9 | 378 | 3.9 | 1.60 | 0.73 |
| FEED-06 | Z2 | 7 | 10,846 | 5.7 | 478 | 5.1 | 1.34 | 0.87 |
| FEED-07 | Z3 | 3 | 13,134 | 6.1 | 678 | 5.1 | 1.55 | 0.93 |
| FEED-08 | Z3 | 2 | 6,830 | 6.0 | 340 | 5.0 | 1.78 | 0.90 |
| FEED-09 | Z3 | 7 | 7,779 | 6.0 | 391 | 5.0 | 1.87 | 0.90 |
| FEED-10 | Z3 | 1 | 2,740 | 6.8 | 154 | 5.8 | 2.70 | 1.00 |
| FEED-11 | Z3 | 1 | 7,066 | 4.9 | 261 | 3.9 | 1.77 | 0.73 |

### Storage (All 7 Tanks — 5 Active = 14,000 m3, 2 Emergency-Only = 1,750 m3)

| Tank | Capacity m3 | Dead m3 | Active Daily | Mean Min Level (m3) | Worst Year (m3) | h/yr at Dead | Years Empty |
|---|---:|---:|---|---:|---:|---:|---:|
| PLANT | 6000 | 228 | Yes | 568 | 228 | 8.7 | 83% |
| T-RN | 3000 | 168 | Yes | 561 | 168 | 5.0 | 47% |
| T-RH | 3000 | 168 | Yes | 274 | 168 | 6.0 | 43% |
| T-Z1 | 2000 | 148 | Yes | 148 | 148 | 29.2 | 100% |
| T-RE | 750 | 123 | No (physical HGL/no booster) | 600 | 600 | 0.0 | 0% |
| T-E1 | 1000 | 128 | No (physical HGL/no booster) | 800 | 800 | 0.0 | 0% |

### Pump Group & PRV Cycle Audit (Phase 6)

| Asset | Type | Cycles/yr (30-yr mean) | Mode |
|---|---|---:|---|
| P-01 | Pump group | 1.7 | VFD / level-controlled (min run/stop 2 h) |
| P-02 | Pump group | 0.6 | VFD / level-controlled (min run/stop 2 h) |
| P-03 | Pump group | 0.8 | VFD / level-controlled (min run/stop 2 h) |
| P-04 | Pump group | 0.6 | VFD / level-controlled (min run/stop 2 h) |
| P-05 | Pump group | 518.9 | VFD / level-controlled (min run/stop 2 h) |
| PRV-02 | PRV | 0.0 | Continuous pilot modulation to HGL setpoint |
| PRV-03 | PRV | 0.0 | Continuous pilot modulation to HGL setpoint |
| PRV-04 | PRV | 0.0 | Continuous pilot modulation to HGL setpoint |
| PRV-05 | PRV | 0.0 | Continuous pilot modulation to HGL setpoint |
| PRV-06 | PRV | 0.0 | Continuous pilot modulation to HGL setpoint |

## 3. Validation: Analytic vs Simulated

| Quantity | Analytic (h/yr unavail) | Simulated | Error |
|---|---:|---:|---:|
| Availability, M500 (single main, no redundancy) | 4.75 | 6.33 | +33% |
| Availability, H900 (single main, no redundancy) | 3.54 | 5.93 | +68% |
| Availability, T1-A (single main, no redundancy) | 1.18 | 1.27 | +8% |
| Availability, T1 (2x600 in parallel, 1 required) | 0.00 | 0.37 | +231576% |
| Availability, P-01 (4 units, 3 required) | 0.21 | 0.37 | +76% |
| Availability, P-02 (3 units, 2 required) | 0.10 | 0.10 | -4% |
| Availability, P-03 (3 units, 2 required) | 0.10 | 0.00 | -100% |
| Availability, P-04 (2 units, 1 required) | 0.03 | 0.00 | -100% |
| Availability, P-05 (2 units, 1 required) | 0.03 | 0.00 | -100% |
| Availability, treatment plant | 29.10 | 29.42 | +1% |

| Quantity | Analytic | Simulated | Error |
|---|---:|---:|---:|
| Drawdown time, T-RN (top to reorder) | 4.26 | 6.12 | +43.7% |
| Cycle length, T-RN (drawdown + refill) | 5.47 | 6.12 | +11.8% |
| Reorder point R, T-RN | 1937.96 | 1747.28 | -9.8% |
| Drawdown time, T-RH (top to reorder) | 2.26 | 4.63 | +105.2% |
| Cycle length, T-RH (drawdown + refill) | 2.50 | 4.63 | +85.4% |
| Reorder point R, T-RH | 2666.42 | 1683.06 | -36.9% |
| Stock-out risk per inlet cycle, nominal (z=1.645) | 0.0500 | 0.0008 | -98.5% |

## 4. Key Engineering Findings

**(a) Population capacity cliff between 110,000 and 135,000.** Across tested populations (10-year runs), mean annual shortage is 18.1 h/yr at 85,344, 59.1 h/yr at 110,000, **1291.6 h/yr at 135,000**, **3334.5 h/yr at 155,000**, and **4707.8 h/yr at 175,000** (peak hour 1062 L/s vs 405 L/s plant). Beyond ~110,000 people the plant cannot refill storage between peaks without expansion.

**(b) Effective daily-cycling storage is 14,000 m3 (5 of 7 tanks, 0.73 days of mean demand).** Peak-shaving dispatch activates T-Z1 (2,000 m3); T-E1 (1,000 m3, TWL 97 m < 124 m HGL) and T-RE (750 m3, TWL 91 m, no booster) remain physically isolated emergency reserves.

**(c) Valve & pump control stability.** Adding a 25% deadband and 4 h dwell times reduced T-RH inlet cycling from 2,603/yr to 1085.7/yr (2.97/day), while P-05 averages 518.9 starts/yr (1.42/day) and all 5 PRVs modulate continuously (0 discrete cycles/yr).

**(d) Standby generation value.** Equipment-only outages with standby generation give 18.5 h/yr (4288 m3/yr) vs 28.0 h/yr (8125 m3/yr) under 4–16 h power outages without standby generation.

## 5. Paired Failure Attribution (Same 30 Seeds)

| Scenario | Mean Shortage h/yr | Paired Reduction vs Base (h/yr) | SE | Years Lower |
|---|---:|---:|---:|---:|
| plant outages switched off | 9.2 | +9.4 | 4.2 | 16/30 |
| pipe breaks switched off | 5.1 | +13.4 | 3.9 | 22/30 |
| pump unit failures switched off | 19.0 | -0.5 | 4.4 | 12/30 |

## 6. Sensitivity Summary

| Population | Shortage h/yr | Unserved m3/yr | Pressure h/yr < 1.5 bar |
|---|---:|---:|---:|
| pop 85344 | 18.1 | 4678 | 66 |
| pop 110000 | 59.1 | 15680 | 345 |
| pop 135000 | 1291.6 | 272034 | 2185 |
| pop 155000 | 3334.5 | 966077 | 4698 |
| pop 175000 | 4707.8 | 1986650 | 7003 |

| Break Rate | Breaks/yr | Shortage h/yr | Unserved m3/yr |
|---|---:|---:|---:|
| break x1.0 | 3.9 | 18.1 | 4678 |
| break x2.0 | 7.1 | 24.1 | 5098 |
| break x3.0 | 9.8 | 32.7 | 3310 |
| break x4.0 | 12.2 | 29.5 | 4271 |

## 7. Declared Assumptions

| Parameter | Value |
|---|---|
| `tank_depth_m` | `{'PLANT': 4.0, 'T-RN': 4.0, 'T-RH': 4.0, 'T-Z1': 4.0, 'T-RE': 3.0, 'T-E1': 4.0}` |
| `break_rate_ductile_per_km_yr` | `0.095` |
| `break_rate_pe_per_km_yr` | `0.007` |
| `break_repair_mean_h` | `6.0` |
| `n_repair_crews` | `2` |
| `pump_mttf_h` | `4000.0` |
| `pump_mttr_h` | `8.0` |
| `plant_mtbf_h` | `1500.0` |
| `plant_mttr_h` | `5.0` |
| `plant_power_outage_h` | `None` |
| `day_factor_sd` | `0.12` |
| `day_factor_clip` | `[0.8, 1.35]` |
| `hour_noise_sigma` | `0.1` |
| `pump_shutoff_factor` | `1.3` |
| `dead_storage_frac` | `0.02` |
| `tz1_outlet_ls` | `68.0` |
| `plant_outlet_hgl` | `131.4` |
| `valve_deadband_min_frac` | `0.25` |
| `valve_close_frac` | `0.98` |
| `valve_min_open_h` | `4.0` |
| `valve_min_close_h` | `4.0` |
| `pump_min_run_h` | `2.0` |
| `pump_min_stop_h` | `2.0` |

See also `ASSUMPTIONS.md` (consolidated master list including EPANET PDD and Agent Layer parameters), `results/pressure_margins.md`, `results/epanet_comparison.md`, and `results/agent_comparison.md`.

## 8. How to Reproduce

```
python simulation/run_all.py
python simulation/attribution.py
python simulation/export_series.py --rep 0 --out simulation/results/timeseries.json --stamp-results
python simulation/epanet_hydraulics.py
python simulation/agents.py
python simulation/make_report.py
```

