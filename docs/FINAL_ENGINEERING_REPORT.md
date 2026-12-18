# New Assiut City Water Distribution System — Final Engineering Simulation & Analytics Report

**Project:** New Assiut Water Digital Twin & Hydraulic-Stochastic Simulation Platform  
**Design Source of Truth:** `design/design_v27-final.json` (63 official service areas, 85,344 population, 221.28 L/s mean demand)  
**Validation Status:** 14 / 14 formal hydraulic, mass-balance, and SimPy verification checks passed (`docs/VALIDATION_REPORT.md`)

---

## 1. System Overview

New Assiut City is supplied by a single raw-water intake on the east bank of the Nile north of the concrete bridge (schematic location; exact coordinates unpublished; 800 mm raw main of 22 km per Chemonics/USAID, Jan 2013) feeding the New Assiut Water Treatment Plant (`PLANT`, 405 L/s = 35,000 m³/day design capacity).

Treated water enters a three-zone distribution hierarchy serving **63 official service areas** (`web/src/data/real_areas.json`, 53 traced boundaries + 10 schematic no-published-boundary areas):
- **Total modeled population:** `85,344` residents.
- **Total mean demand:** `221.28 L/s` (`19,118.6 m³/day`, peak demand `517.77 L/s` at diurnal peak factor `2.34`).
- **Storage infrastructure:** `15,750 m³` nominal across 7 tanks; `14,000 m³` active across 5 operational tanks (`T-P1` 3,000 m³, `T-P2` 3,000 m³, `T-RN` 3,000 m³, `T-RH` 3,000 m³, `T-Z1` 2,000 m³), while `T-E1` (1,000 m³) and `T-RE` (750 m³) are physically isolated standby/expansion tanks.
- **Pressure zones:** Zone 1 (HGL `124 m`, served via `PRV-02`/`PRV-06` and `T-Z1`), Zone 2 (HGL `136 m`, boosted via `P-02`), and Zone 3 (HGL `148 m`, boosted via `P-03`/`P-04`, elevated tanks `T-RN` and `T-RH`).
- **Distribution network:** 11 primary feeders (`FEED-01` through `FEED-11`), transmission trunks (`TRK-*`), 5 pump stations with N+1 redundancy, and 2 pressure-reducing valves (`PRV-02`, `PRV-06`).

---

## 2. Modeling Assumptions & Data Provenance

Every parameter is separated into documented/measured sources versus declared engineering assumptions (`ASSUMPTIONS.md`):

| Category | Parameter | Value | Provenance |
|---|---|---|---|
| **Documented Design** | Plant capacity | `405 L/s` (`35,000 m³/day`) | `design/design_v27-final.json` |
| **Documented Design** | Service areas & population | `63 areas`, `85,344 pop`, `221.28 L/s` | `design/design_v27-final.json` & `real_areas.json` |
| **Documented Design** | Raw-water main length | `22 km`, DN 800 mm (east bank) | Chemonics / USAID (Jan 2013) |
| **Documented Design** | Pressure zone HGL targets | `124 m / 136 m / 148 m` | `design/design_v27-final.json` |
| **Declared Assumption** | Hazen-Williams roughness `C` | `130` (DI/HDPE mains) | Standard engineering practice (AWWA) |
| **Declared Assumption** | Non-revenue water / leakage | Included in `200 L/cap/day` gross demand (`explicit leakage = 0 m³`) | Unmetered in source design; declared transparently |
| **Declared Assumption** | Pipe break rate & repair time | Length-scaled Poisson (`~3.3–3.7 breaks/yr`), mean repair `6 h` (pipes), `8 h` (pumps), `5 h` (plant) | Literature water main reliability ranges |
| **Declared Assumption** | Crew travel speed | `25 km/h` from `PLANT` depot (Haversine distance) | Urban utility vehicle travel estimate |
| **Declared Assumption** | Household rooftop storage | `0.5 m³` per household (`4.2 persons/HH`), post-outage refill `1.35×` for `2 h` | Typical Egyptian urban rooftop tank practice |
| **Declared Assumption** | Emergency water tankers | `20 m³` capacity, `25 km/h`, `0.5 h` refill, `0.75 h` discharge, fleet `0–6` trucks | Operational civil-defense / utility tanker estimate |

---

## 3. Hydraulic Model Methodology & Validation

The hydraulic layer (`simulation/epanet_hydraulics.py`) builds a full **WNTR / EPANET 2.2** network directly from `design/design_v27-final.json` on all 63 area junctions, using **Pressure-Driven Demand (PDD)** (`minimum_pressure = 0 m`, `required_pressure = 15 m` / `1.47 bar`):
- **Connectivity & physical bounds:** 63/63 areas connected to `RES_PLANT`; 5/5 pump head-flow curves strictly monotonic; 24-hour EPS converges with zero negative pressures (`min = 14.68 m` = `1.44 bar` at peak hour) and all active tanks within `[3.00 m, 4.00 m]`.
- **Coupled failure hydraulics:** Closing `FEED-04` for 6 hours (`h=6..12`) directly in EPANET PDD produces `642.9 m³` hydraulic shortage across `AREA-37`, `AREA-38`, and `AREA-43`; a simultaneous dual break (`FEED-04 + FEED-06`) escalates shortage to `4,044.4 m³` over 24 h.
- **Discrepancy vs. simplified HGL model:** Zone 1 agrees within `-0.02` to `+0.08 bar`. Zones 2 and 3 run `+0.90` to `+1.28 bar` higher in EPANET at peak hour because `P-02`/`P-03`/`P-04` operate left of design duty on their `H = H0 - aQ²` curves plus ~3 m dynamic tank head. Both models are retained transparently without forcing artificial agreement.
- **Mass balance & SimPy verification:** Over a 720-hour failure-free run, `|ΔStorage - (Production - Supply)| = 0.000000 m³`. Over an 8,760-hour stochastic year, `|Supply + Shortage - Demand| = 0.000000 m³`. All 14 checks in `simulation/validation.py` pass (`docs/VALIDATION_REPORT.md`).

---

## 4. Household Behavior & Emergency Tanker Model

The agent layer (`simulation/agents.py`) overlays three operational behaviors on the SimPy + hydraulic core:
1. **Household rooftop storage:** Buffers short interruptions up to `0.5 m³/HH`; once restored, households trigger a `1.35×` refill surge over 2 hours to replenish depleted rooftop tanks.
2. **Emergency water tankers:** Dispatched from `PLANT` (`20 m³/trip`) to areas with active unmet demand exceeding `10 m³`, prioritized by largest unserved volume, subject to finite fleet size (`2`, `4`, or `6` tankers), travel time, refill time, and delivery time.
3. **Impact (30 paired seeds, `exp_F_agents_on` vs `exp_A_baseline`):** Household rooftop storage + 4 emergency tankers reduce annual unserved volume by **42.3%** (`4,288.3 m³/yr` → `2,474.5 m³/yr`) and raise volumetric reliability from `99.939%` to `99.965%`.

---

## 5. Failure Modeling

Stochastic disruptions are generated per seed over an 8,760-hour (1-year) operational horizon after warm-up:
- **Pipe breaks:** Independent Poisson processes on each trunk and feeder scaled by length and `break_scale` (`~3.33 breaks/yr` at `1.0×`, `6.40/yr` at `2.0×`, `8.80/yr` at `3.0×`).
- **Pump & plant outages:** Random pump unit failures (absorbed by N+1 standby unless simultaneous) and plant/power outages (`power_outage` scenario disables backup generators).

---

## 6. Repair Crew Dispatching & Emergency Response

`simulation/model.py` implements `simpy.PriorityResource` repair crews with Haversine travel times from `PLANT` and compares 4 policies (`simulation/dispatch_policies.py`, 15 paired seeds):

### 6.1 Dispatch Policy Comparison (`break_scale = 1.0×`, 2 crews vs `3.0×`, 1 crew)

| Regime | Policy | Shortage (h/yr) | Unserved (m³/yr) | Avg Wait (h) | Avg Response (h) | Max Queue | Crew Util (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| Baseline (`1×`, 2 crews) | `fcfs` | 16.80 | 4,101.6 | 0.009 | 0.009 | 1 | 1.528% |
| Baseline (`1×`, 2 crews) | `priority` / `nearest` / `severity` | 17.93 | 4,155.3 | 0.013 | 0.363 | 1 | 1.595% |
| Stress (`3×`, 1 crew) | `fcfs` | 32.47 | 4,452.4 | 0.260 | 0.260 | 2 | 3.212% |
| Stress (`3×`, 1 crew) | `priority` / `nearest` / `severity` | 34.20 | 4,613.6 | 0.267 | 0.623 | 2 | 3.367% |

*Finding:* Because annual break frequency is low (`3.3–8.8 breaks/yr`), crew utilization remains `1.5%–3.4%` and queue contention is rare (`max queue ≤ 2`). Adding explicit Haversine travel time (`~0.35 h` average transit) dominates queueing delay; dispatch ordering only differentiates outcomes during extreme multi-break storms.

### 6.2 Emergency Tanker Fleet Sizing (15 Paired Seeds, with HH Storage)

| Tankers (`20 m³` each) | Shortage (h/yr) | Unserved (m³/yr) | Tanker Relief (m³/yr) | HH Buffered (m³/yr) | Unserved Reduction vs 0 |
|---:|---:|---:|---:|---:|---:|
| 0 (no agents) | 16.80 | 4,101.6 | 0.0 | 0.0 | — |
| 2 | 15.87 | 2,294.3 | 189.5 | 1,404.1 | **-44.1%** |
| 4 | 15.80 | 2,127.9 | 355.9 | 1,404.1 | **-48.1%** |
| 6 | 15.80 | 1,972.6 | 511.2 | 1,404.1 | **-51.9%** |

---

## 7. Smart Control Strategies (Tanks, Pumps, PRVs)

Three control policies were benchmarked across **30 identical paired seeds** (`simulation/control_policies.py`):

| Policy | Shortage h/yr (mean ± SD) | Unserved (m³/yr) | Pressure Viol. (h/yr) | `T-RH` Valve Cycles/yr | `T-RN` Cycles/yr | `T-Z1` Cycles/yr | `P-05` Starts/yr | PRV Discrete Cycles | Pump Energy (MWh/yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `legacy` | 18.23 ± 20.7 | 4,031.7 | 54.1 | **1,987.9** | 750.4 | 1.2 (idle) | 1.2 | 0.0 | 2,558.87 |
| `hysteresis` | 18.53 ± 21.3 | 4,288.3 | 62.5 | **1,085.7** (-45.4%) | 894.0 | 388.0 | 518.9 | 0.0 | 2,573.61 |
| `demand_aware` | **17.77 ± 19.6** | 4,165.4 | 62.3 | **1,110.6** (-44.1%) | 937.0 | 393.5 | 488.8 | 0.0 | 2,575.31 |

*Trade-off:*
- `legacy` triggers ~1,988 valve cycles/yr on `T-RH` (mechanical wear hazard) and leaves the 2,000 m³ `T-Z1` tank essentially idle (`1.2 cycles/yr`).
- `hysteresis` enforces a 4-hour minimum valve dwell, 2-hour pump min run/stop, and activates `T-Z1` peak-shaving, cutting `T-RH` cycling by **45.4%** at a minor +0.30 h/yr shortage trade-off.
- `demand_aware` pre-fills tanks during off-peak night hours (`00:00–06:00`) while preserving daytime deadband, achieving the **lowest shortage hours (`17.77 h/yr`)**, **-44.1% fewer `T-RH` cycles**, and continuous PRV modulation (`0` discrete valve flips) for `+0.64%` pump energy (`+16.4 MWh/yr`).

---

## 8 & 9. Experiment Design & Statistical Methodology

`simulation/experiments.py` executes 15 structured scenarios covering Experiments **A through J** using controlled, reproducible random seeds (`seed = 1..N`). For every scenario, we compute mean, median, standard deviation, min/max, 5th/95th percentiles, and two-sided **95% Student-$t$ confidence intervals** (`t_{0.975, n-1}`), alongside volumetric reliability, service continuity, MTBF, MTTR, pressure violation hours, and 63-area reliability rankings. Statistical figures are saved in `simulation/figures/fig6_mc_distributions.png` and `simulation/figures/fig7_scenario_ci_comparison.png`.

---

## 10. Comprehensive Experiment Results (Experiments A–J)

| ID | Scenario Description | $n$ | Shortage h/yr Mean (Median) | 95% CI (h/yr) | Unserved (m³/yr) | Vol. Reliability (%) | Breaks/yr | MTTR (h) | Press. Viol. (h/yr) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `exp_A_baseline` | Baseline (85.3k, hysteresis, 2 crews) | 30 | 18.53 (10.0) | [10.46, 26.61] | 4,288.3 | 99.939% | 3.33 | 8.00 | 62.5 |
| `exp_B_pop_110k` | Demand Growth: 110,000 pop (+28.9%) | 10 | 59.10 (57.0) | [43.25, 74.95] | 15,680.5 | 99.827% | 3.70 | 7.96 | 344.6 |
| `exp_B_pop_135k` | Demand Growth: 135,000 pop (+58.2%) | 10 | **1,291.60** (1,313.5) | [1,232.88, 1,350.32] | **272,033.9** | **97.545%** | 3.70 | 7.96 | 2,185.3 |
| `exp_C_pump_p01` | Pump Failure: 1 unit out at `P-01` | 10 | 16.80 (15.0) | [8.89, 24.71] | 3,448.1 | 99.951% | 1.60 | 8.03 | 51.3 |
| `exp_C_pump_p03` | Pump Failure: 1 unit out at `P-03` | 10 | 16.80 (15.0) | [8.89, 24.71] | 3,448.1 | 99.951% | 1.60 | 8.03 | 51.3 |
| `exp_D_breaks_2x` | Pipe Failures: 2× break rate | 10 | 24.10 (18.0) | [11.42, 36.78] | 5,098.0 | 99.927% | 6.40 | 7.62 | 81.2 |
| `exp_D_breaks_3x` | Pipe Failures: 3× break rate | 10 | 32.70 (29.5) | [20.08, 45.32] | 3,310.1 | 99.953% | 8.80 | 7.47 | 51.2 |
| `exp_E_crews_1` | Repair Capacity: 1 crew | 10 | 18.90 (17.5) | [7.49, 30.31] | 4,758.5 | 99.932% | 3.80 | 7.73 | 67.8 |
| `exp_E_crews_3` | Repair Capacity: 3 crews | 10 | 19.80 (18.5) | [8.15, 31.45] | 4,840.5 | 99.931% | 3.70 | 7.94 | 70.6 |
| `exp_F_agents_on` | Household Storage + 4 Tankers | 30 | 17.87 (11.0) | [9.87, 25.87] | **2,474.5** | **99.965%** | 3.33 | 7.66 | 60.4 |
| `exp_G_legacy` | Control: Legacy thresholds | 15 | 17.33 (15.0) | [6.86, 27.81] | 3,949.4 | 99.944% | 3.60 | 7.92 | 51.3 |
| `exp_G_demand_aware` | Control: Demand-aware night pre-fill | 15 | 16.40 (15.0) | [7.06, 25.75] | 4,076.2 | 99.942% | 3.60 | 7.92 | 57.7 |
| `exp_H_combined_stress` | Combined: 110k + 2× breaks + power | 10 | **78.90** (79.0) | [70.67, 87.14] | **21,006.5** | 99.767% | 6.30 | 7.73 | 397.5 |
| `exp_I_repair_10h` | Sensitivity: Mean pipe repair 10 h | 10 | 28.00 (25.0) | [10.95, 45.05] | 6,443.3 | 99.908% | 3.70 | 8.38 | 100.6 |
| `exp_J_combined_ops` | Combined Ops (demand_aware + 3 crews + severity + 4 tankers + HH) | 15 | **16.07** (13.0) | [6.98, 25.16] | **2,300.9** | **99.967%** | 3.60 | 7.55 | 54.3 |

### 10.1 Most Vulnerable Service Areas (30-Seed Baseline Ranking)

| Rank | Area ID | Area Name (Arabic) | Hayy | Feeder | Zone | Pop | Shortage (h/yr) | Unserved (m³/yr) | Min Op. Pressure (bar) | Continuity (%) |
|---:|---|---|---|---|---|---:|---:|---:|---:|---:|
| 1 | `AREA-42` | إسكان اجتماعي 5 | المرحلة الثانية | `FEED-01` | 1 | 3,143 | 8.90 | 182.6 | 0.14 | 99.898% |
| 2 | `AREA-41` | إسكان اجتماعي 4 | المرحلة الثانية | `FEED-01` | 1 | 2,498 | 8.90 | 145.2 | 0.72 | 99.898% |
| 3 | `AREA-05` | جامعة أسيوط التكنولوجية | المرحلة الثانية | `FEED-01` | 1 | 0 | 8.90 | 4.5 | 0.33 | 99.898% |
| 4 | `AREA-54` | كمبوند درة أسيوط | المرحلة الثانية | `FEED-01` | 1 | 0 | 8.90 | 4.0 | 0.82 | 99.898% |
| 5 | `AREA-53` | كمبوند القضاة | المرحلة الثانية | `FEED-01` | 1 | 0 | 8.90 | 3.8 | 1.21 | 99.898% |

*Root Cause:* All five highest-shortage areas sit on the single long radial `FEED-01` trunk in Phase 2 (Zone 1), where any `FEED-01` break isolates downstream demand until repair completes.

---

## 11. Sensitivity Analysis Summary

1. **Population / Demand Cliff (Highest Sensitivity):** Moving from `85,344` → `110,000` triples shortage hours (`18.5` → `59.1 h/yr`, non-overlapping 95% CIs). Moving to `135,000` triggers a **catastrophic capacity cliff** (`1,291.6 h/yr`, `272,034 m³/yr` unserved) because peak demand exceeds the 405 L/s plant + active storage buffer.
2. **Repair Duration (`6 h` → `10 h`):** Increases shortage hours by **+51.1%** (`18.5` → `28.0 h/yr`) and unserved volume by **+50.3%** (`4,288` → `6,443 m³/yr`).
3. **Break Frequency (`1×` → `2×` → `3×`):** Scales shortage hours nearly linearly (`18.5` → `24.1` → `32.7 h/yr`).
4. **Combined Stress (`exp_H`):** Combining 110k population + 2× breaks + power outage compounds shortage to `78.9 h/yr` (`21,007 m³/yr`), exceeding the sum of individual break/outage penalties due to depleted tank reserves.
5. **Pump N+1 Redundancy (`exp_C`):** Single-unit failures at `P-01` or `P-03` show zero statistically significant degradation relative to baseline, confirming N+1 standby adequacy at 85,344 population.

---

## 12. Limitations & Field Validation Requirements

| Aspect | Model-Supported Conclusion | Requires Real-World Field Measurement |
|---|---|---|
| **Capacity Cliff (110k–135k)** | Strongly supported by mass balance & 405 L/s plant limit. | Actual diurnal peak factor (`2.34` assumed) and real per-capita consumption (`200 L/cap/day` design). |
| **Zone 1 vs Zone 2/3 Pressures** | EPANET PDD and HGL trends validated structurally. | Field pressure logger calibration, true pipe roughness `C`, and actual pump curves (`H-Q` tests). |
| **Physical Leakage (NRW)** | Explicitly folded into gross demand (`0 m³` separate leakage). | District meter readings / minimum night flow (MNF) audits to separate real losses from consumption. |
| **Repair & Tanker Operations** | Quantifies relative benefit of tankers (`-42%` to `-52%` unserved) and crew sizing. | Utility work-order logs (actual MTBF, MTTR, crew dispatch latency, and real road traffic speeds). |
| **10 No-Boundary Areas** | Allocated cleanly via documented rule; shown as schematic points. | Official NUCA GIS parcel polygons for the 10 unmapped expansion areas. |

---

## 13. Quantified Engineering Recommendations

1. **Adopt `demand_aware` Tank/Pump/PRV Control Immediately (Zero CapEx):** Reduces `T-RH` valve cycling by **44.1%** (`1,988` → `1,111 cycles/yr`), brings the idle 2,000 m³ `T-Z1` tank into active daily peak-shaving (`394 cycles/yr`), and trims baseline shortage hours to `17.77 h/yr` (at `+0.64%` pump energy).
2. **Maintain a 4-Tanker Emergency Fleet + Encourage Rooftop Storage:** Under `exp_J_combined_ops`, pairing `demand_aware` control with 4 emergency tankers (`20 m³`) and household rooftop buffering cuts annual unserved water by **46.3%** (`4,288` → `2,301 m³/yr`) and boosts volumetric reliability to **99.967%**.
3. **Prioritize Redundancy / Isolation Valving on `FEED-01` (Phase 2):** `AREA-42` (`إسكان اجتماعي 5`, 3,143 pop) and `AREA-41` (`إسكان اجتماعي 4`, 2,498 pop) account for the highest per-area shortage (`8.90 h/yr`, `327.8 m³/yr` combined) due to radial dependence on `FEED-01`. Adding sectionalizing valves or a looped tie-in directly mitigates the city's #1 single-point feeder vulnerability.
4. **Plan Treatment Plant Expansion Before Population Crosses 110,000:** The network cannot support 135,000+ residents without plant capacity expansion above `405 L/s` (the legacy 175,000 growth claim is hydraulically infeasible).
5. **Focus Maintenance KPIs on Repair Duration (MTTR) Over Adding Extra Crews:** At current break rates (`3.3/yr`), 2 crews are utilized `< 2%` of the time; cutting mean pipe repair time (`10 h` → `6 h`) saves `~2,155 m³/yr` unserved water, whereas adding a 3rd crew yields negligible baseline gain.
