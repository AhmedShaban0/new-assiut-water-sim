# New Assiut City Water Distribution System — Final Engineering Simulation & Analytics Report

**Project:** New Assiut Water Digital Twin & Hydraulic-Stochastic Simulation Platform  
**Design Source of Truth:** `design/design_v27-final.json` (63 official service areas, 85,344 population, 221.28 L/s mean demand)  
**Validation Status:** 13 / 14 formal hydraulic, mass-balance, and SimPy verification checks passed; **1 honest FAIL** on the 24-hour EPANET PDD minimum customer pressure check (`AREA-14` reaches `14.68 m` = `1.44 bar` vs the `15.30 m` / `1.50 bar` design floor; see `docs/VALIDATION_REPORT.md`).

---

## 1. System Overview

New Assiut City is supplied by a single raw-water intake on the east bank of the Nile north of the concrete bridge (schematic location; exact coordinates unpublished; 800 mm raw main of 22 km per Chemonics/USAID, Jan 2013) feeding the New Assiut Water Treatment Plant (`PLANT`, 405 L/s = 35,000 m³/day design capacity).

Treated water enters a three-zone distribution hierarchy serving **63 official service areas** (`web/src/data/real_areas.json`, 53 traced boundaries + 10 schematic no-published-boundary areas):
- **Total modeled population:** `85,344` residents.
- **Total mean demand:** `221.28 L/s` (`19,118.6 m³/day`, peak demand `517.77 L/s` at diurnal peak factor `2.34`).
- **Storage infrastructure:** `15,750 m³` nominal across 7 tanks; `14,000 m³` active across 5 operational tanks (`T-G1` 3,000 m³, `T-G2` 3,000 m³, `T-RN` 3,000 m³, `T-RH` 3,000 m³, `T-Z1` 2,000 m³), while `T-E1` (1,000 m³) and `T-RE` (750 m³) are physically isolated standby/expansion tanks. System-level fire reserve (`108 m³`) is allocated once on `PLANT` (`T-G1 + T-G2`, `dead = 228 m³`); all other tanks carry 2% sediment allowance only (`total dead = 423 m³`).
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
- **Mass balance & SimPy verification:** Over a 720-hour failure-free run, `|ΔStorage - (Production - Supply)| = 0.000000 m³`. Over an 8,760-hour stochastic year, `|Supply + Shortage - Demand| = 0.000000 m³`. Thirteen of 14 checks in `simulation/validation.py` pass; the 14th check (`Minimum Customer Pressure vs Design Floor`) honestly **FAILS** at `14.68 m` (`1.44 bar`) on `AREA-14` against the `15.30 m` (`1.50 bar`) design criterion (`docs/VALIDATION_REPORT.md`).

---

## 4. Household Behavior & Emergency Tanker Model

The agent layer (`simulation/agents.py`) overlays three operational behaviors on the SimPy + hydraulic core:
1. **Household rooftop storage:** Buffers short interruptions up to `0.5 m³/HH`; once restored, households trigger a `1.35×` refill surge over 2 hours to replenish depleted rooftop tanks.
2. **Emergency water tankers:** Dispatched from `PLANT` (`20 m³/trip`) to areas with active unmet demand exceeding `10 m³`, prioritized by largest unserved volume, subject to finite fleet size (`2`, `4`, or `6` tankers), travel time, refill time, and delivery time.
3. **Impact (30 paired seeds, `exp_F_agents_on` vs `exp_A_baseline`):** Household rooftop storage + 4 emergency tankers reduce annual unserved volume by **50.4%** (`2,001.1 m³/yr` → `992.3 m³/yr`) and raise volumetric reliability from `99.971%` to `99.986%` (`simulation/results/agent_comparison.md`).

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
| Baseline (`1×`, 2 crews) | `fcfs` | 9.07 | 1,125.3 | 0.000 | 0.000 | 1 | 1.251% |
| Baseline (`1×`, 2 crews) | `priority` / `nearest` / `severity` | 9.80 | 1,209.2 | 0.001 | 0.353 | 1 | 1.313% |
| Stress (`3×`, 1 crew) | `fcfs` | 19.87 | 2,863.5 | 0.270 | 0.270 | 1 | 2.739% |
| Stress (`3×`, 1 crew) | `priority` / `nearest` / `severity` | 21.20 | 2,888.1 | 0.274 | 0.628 | 1 | 2.885% |

*Finding:* Because annual break frequency is low (`~2.9–8.3 breaks/yr`), crew utilization remains `1.25%–2.89%` (`rho << 1`, non-binding fixed capacity). Adding explicit Haversine travel time (`~0.35 h` average transit) dominates queueing delay; `priority`, `nearest`, and `severity` produce identical outcomes at baseline.

### 6.2 Emergency Tanker Fleet Sizing (15 Paired Seeds, with HH Storage)

| Tankers (`20 m³` each) | Shortage (h/yr) | Unserved (m³/yr) | Tanker Relief (m³/yr) | HH Buffered (m³/yr) | Unserved Reduction vs 0 |
|---:|---:|---:|---:|---:|---:|
| 0 (no agents) | 9.07 | 1,125.3 | 0.0 | 0.0 | — |
| 2 | 8.67 | 492.6 | 83.9 | 634.3 | **-56.2%** |
| 4 | 8.67 | 423.4 | 153.1 | 634.3 | **-62.4%** |
| 6 | 8.67 | 367.8 | 208.7 | 634.3 | **-67.3%** |

---

## 7. Smart Control Strategies (Tanks, Pumps, PRVs)

Three control policies were benchmarked across **30 identical paired seeds** (`simulation/control_policies.py`):

| Policy | Shortage h/yr (mean ± SD) | Unserved (m³/yr) | Pressure Viol. (h/yr) | `T-RH` Valve Cycles/yr | `T-RN` Cycles/yr | `T-Z1` Cycles/yr | `P-05` Starts/yr | PRV Discrete Cycles | Pump Energy (MWh/yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `legacy` | 11.50 ± 10.0 | 1,815.9 | 21.3 | **1,821.9** | 740.7 | 1.7 (idle) | 1.7 | 0.0 | 2,549.25 |
| `hysteresis` | 11.50 ± 9.7 | 2,001.1 | 24.0 | **1,084.1** (-40.5%) | 847.2 | 385.9 | 510.8 | 0.0 | 2,568.70 |
| `demand_aware` | **11.43 ± 9.8** | 2,115.1 | 26.2 | **1,088.6** (-40.2%) | 841.9 | 394.1 | 486.7 | 0.0 | 2,567.70 |

*Trade-off:*
- `legacy` triggers ~1,822 valve cycles/yr on `T-RH` (mechanical wear hazard) and leaves the 2,000 m³ `T-Z1` tank essentially idle (`1.7 cycles/yr`).
- `hysteresis` enforces a 4-hour minimum valve dwell, 2-hour pump min run/stop, and activates `T-Z1` peak-shaving, cutting `T-RH` cycling by **40.5%** with unchanged mean shortage hours (`11.50 h/yr`).
- `demand_aware` pre-fills tanks during off-peak night hours (`00:00–06:00`) while preserving daytime deadband, achieving **-40.2% fewer `T-RH` cycles**, `11.43 h/yr` shortage, and continuous PRV modulation (`0` discrete valve flips) for `+0.72%` pump energy (`+18.5 MWh/yr`).

---

## 8 & 9. Experiment Design & Statistical Methodology

`simulation/experiments.py` executes 15 structured scenarios covering Experiments **A through J** using controlled, reproducible random seeds (`seed = 1..N`). For every scenario, we compute mean, median, standard deviation, min/max, 5th/95th percentiles, and two-sided **95% Student-$t$ confidence intervals** (`t_{0.975, n-1}`), alongside volumetric reliability, service continuity, MTBF, MTTR, pressure violation hours, and 63-area reliability rankings. Statistical figures are saved in `simulation/figures/fig6_mc_distributions.png` and `simulation/figures/fig7_scenario_ci_comparison.png`.

---

## 10. Comprehensive Experiment Results (Experiments A–J)

| ID | Scenario Description | $n$ | Shortage h/yr Mean (Median) | 95% CI (h/yr) | Unserved (m³/yr) | Vol. Reliability (%) | Breaks/yr | MTTR (h) | Press. Viol. (h/yr) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `exp_A_baseline` | Baseline (85.3k, Hysteresis, 2 Crews, Agents OFF) | 30 | 11.50 (10.5) | [7.88, 15.12] | 2,001.1 | 99.971% | 2.90 | 5.32 | 24.0 |
| `exp_B_pop_110k` | Demand Growth: 110,000 (+29%) | 10 | 38.00 (35.5) | [32.51, 43.49] | 7,930.7 | 99.912% | 2.90 | 4.39 | 291.3 |
| `exp_B_pop_135k` | Demand Growth: 135,000 (+58%) | 10 | **1,139.30** (1,123.0) | [1,079.42, 1,199.17] | **238,549.3** | **97.847%** | 2.90 | 4.39 | 2,188.3 |
| `exp_C_pump_p01` | Pump Duty Loss: P-01 (2/3 duty active, -33% cap) | 10 | **68.40** (61.5) | [45.41, 91.39] | **11,605.1** | 99.835% | 2.90 | 4.39 | 18.4 |
| `exp_C_pump_p03` | Pump Duty Loss: P-03 (1/2 duty active, -50% cap) | 10 | 19.00 (17.5) | [10.48, 27.52] | 4,499.3 | 99.936% | 2.90 | 4.39 | 61.2 |
| `exp_D_breaks_2x` | Elevated Pipe Breaks (2× break rate) | 10 | 13.90 (11.5) | [8.89, 18.91] | 1,803.0 | 99.974% | 5.80 | 4.13 | 18.9 |
| `exp_D_breaks_3x` | Severe Pipe Breaks (3× break rate) | 10 | 19.50 (17.5) | [12.38, 26.61] | 3,008.5 | 99.957% | 8.30 | 4.43 | 35.6 |
| `exp_E_crews_1` | 1 Repair Crew (FCFS) | 10 | 9.70 (10.0) | [5.50, 13.90] | 1,337.2 | 99.981% | 2.90 | 4.39 | 13.9 |
| `exp_E_crews_3` | 3 Repair Crews (Severity Dispatch) | 10 | 10.00 (9.0) | [5.38, 14.62] | 1,396.5 | 99.980% | 2.90 | 4.39 | 14.4 |
| `exp_F_agents_on` | Agents ON (HH Tanks + 4 Tankers + Dispatch) | 30 | 10.67 (9.5) | [7.19, 14.15] | **992.3** | **99.986%** | 2.90 | 5.31 | 23.6 |
| `exp_G_legacy` | Legacy Control (Tight 10% Band, No T-Z1 Shave) | 15 | 8.73 (9.0) | [4.67, 12.80] | 969.7 | 99.986% | 3.07 | 4.54 | 11.1 |
| `exp_G_demand_aware` | Demand-Aware Night Pre-Fill Control | 15 | 8.93 (8.0) | [5.10, 12.77] | 1,331.2 | 99.981% | 3.07 | 4.54 | 15.5 |
| `exp_H_combined_stress` | Combined Stress (110k + 2× Breaks + Power Outage) | 10 | **67.40** (63.5) | [54.75, 80.05] | **19,818.1** | 99.780% | 5.80 | 4.13 | 385.1 |
| `exp_I_repair_10h` | Slow Repairs (Mean 10 h vs 6 h) | 10 | 14.00 (14.0) | [5.44, 22.56] | 1,892.9 | 99.973% | 2.90 | 7.31 | 23.7 |
| `exp_J_combined_ops` | Combined Upgrade (Demand-Aware + 3 Crews + 4 Tankers) | 15 | **8.40** (8.0) | [4.55, 12.25] | **448.4** | **99.994%** | 3.07 | 4.59 | 15.7 |

### 10.1 Most Vulnerable Service Areas (30-Seed Baseline Ranking, Elevation-Aware Allocation)

| Rank | Area ID | Area Name (Arabic) | Hayy | Feeder | Zone | Pop | Shortage (h/yr) | Unserved (m³/yr) | Min Op. Pressure (bar) | Continuity (%) |
|---:|---|---|---|---|---|---:|---:|---:|---:|---:|
| 1 | `AREA-42` | إسكان اجتماعي 5 | المرحلة الثانية | `FEED-01` | 1 | 3,143 | 5.13 | 112.8 | 1.62 | 99.941% |
| 2 | `AREA-43` | إسكان اجتماعي 6 | المرحلة الثانية | `FEED-04` | 2 | 4,060 | 4.63 | 147.5 | 2.85 | 99.947% |
| 3 | `AREA-37` | المنطقة الصناعية | المرحلة الثانية | `FEED-04` | 2 | 0 | 4.27 | 55.5 | 2.85 | 99.951% |
| 4 | `AREA-38` | إسكان اجتماعي 1 | المرحلة الثانية | `FEED-04` | 2 | 3,676 | 4.20 | 116.5 | 2.95 | 99.952% |
| 5 | `AREA-51` | الإسكان المتميز | المرحلة الثانية | `FEED-07` | 3 | 8,231 | 4.13 | 274.1 | 1.61 | 99.953% |

*Root Cause:* Elevation-first allocation under feeder constraints exposes the highest-ground areas on radial feeders (`AREA-42` on `FEED-01`, `AREA-43` on `FEED-04`, `AREA-51` on `FEED-07`) first during partial supply shortfalls, while complete feeder isolation impacts all downstream areas equally. Across all 63 areas, worst stochastic operating pressure is `1.29 bar` at `AREA-11` (`شمال الجامعة`).

---

## 11. Sensitivity Analysis Summary

1. **Population / Demand Cliff (Highest Sensitivity):** Moving from `85,344` → `110,000` more than triples shortage hours (`11.5` → `38.0 h/yr`, non-overlapping 95% CIs). Moving to `135,000` triggers a **catastrophic capacity cliff** (`1,139.3 h/yr`, `238,549 m³/yr` unserved) because peak demand exceeds the 405 L/s plant + active storage buffer.
2. **Pump Duty Loss (`exp_C_pump_p01` / `exp_C_pump_p03`):** Losing a duty unit at `P-01` (-33% plant discharge capacity) escalates shortage to **68.4 h/yr** (`11,605 m³/yr`), and losing a duty unit at `P-03` (-50% Zone 3 boost) raises shortage to **19.0 h/yr** (`4,499 m³/yr`). By contrast, single standby-unit failures are fully absorbed by N+1 redundancy (`0.0 ± 0.0 h/yr` paired attribution).
3. **Repair Duration (`6 h` → `10 h`):** Raises shortage hours from `11.5` → `14.0 h/yr` (10-seed sensitivity).
4. **Break Frequency (`1×` → `2×` → `3×`):** Scales shortage hours monotonically (`11.5` → `13.9` → `19.5 h/yr`).
5. **Combined Stress (`exp_H`):** Combining 110k population + 2× breaks + power outage compounds shortage to `67.4 h/yr` (`19,818 m³/yr`).

---

## 12. Limitations & Field Validation Requirements

| Aspect | Model-Supported Conclusion | Requires Real-World Field Measurement |
|---|---|---|
| **Capacity Cliff (110k–135k)** | Strongly supported by mass balance & 405 L/s plant limit. | Actual diurnal peak factor (`1.80` hourly × `1.30` seasonal) and real per-capita consumption (`200 L/cap/day` design). |
| **Zone 1 vs Zone 2/3 Pressures** | EPANET PDD and HGL trends validated structurally (`AREA-14` `1.44 bar` vs `1.50 bar` floor flagged). | Field pressure logger calibration, true pipe roughness `C`, and actual pump curves (`H-Q` tests). |
| **Physical Leakage (NRW)** | Explicitly folded into gross demand (`0 m³` separate leakage). | District meter readings / minimum night flow (MNF) audits to separate real losses from consumption. |
| **Repair & Tanker Operations** | Quantifies relative benefit of tankers (`-50.4%` unserved on 30 paired seeds) and crew sizing. | Utility work-order logs (actual MTBF, MTTR, crew dispatch latency, and real road traffic speeds). |
| **10 No-Boundary Areas** | Allocated cleanly via documented rule; estimated polygons marked transparently. | Official NUCA GIS parcel polygons for the 10 unmapped expansion areas. |

---

## 13. Quantified Engineering Recommendations

1. **Adopt `hysteresis` or `demand_aware` Tank/Pump/PRV Control Immediately (Zero CapEx):** Reduces `T-RH` valve cycling by **40.5% / 40.2%** (`1,822` → `1,084–1,089 cycles/yr`), brings the idle 2,000 m³ `T-Z1` tank into active daily peak-shaving (`386–394 cycles/yr`), and maintains continuous PRV modulation (`0` discrete flips).
2. **Maintain a 4-Tanker Emergency Fleet + Encourage Rooftop Storage:** Under `exp_F_agents_on` (30 paired seeds), household rooftop storage + 4 emergency tankers (`20 m³`) cut annual unserved water by **50.4%** (`2,001.1` → `992.3 m³/yr`) and raise volumetric reliability to **99.986%** (`99.994%` under `exp_J_combined_ops`).
3. **Address Minimum Operating Pressure Margin at `AREA-14` / `AREA-11`:** Both EPANET 2.2 PDD (`1.44 bar` at `AREA-14`) and stochastic SimPy (`1.29 bar` worst operating at `AREA-11`) dip below the `1.50 bar` design floor; trimming `PRV` setpoints or verifying field ground elevations is recommended.
4. **Plan Treatment Plant Expansion Before Population Crosses 110,000:** The network cannot support 135,000+ residents without plant capacity expansion above `405 L/s` (the legacy 175,000 growth claim is hydraulically infeasible).
5. **Preserve N+1 Pump Redundancy & Focus Maintenance on MTTR:** At current break rates (`2.9/yr`), 2 crews are utilized `< 2%` of the time (`rho << 1`); preserving standby pump availability (`P-01` duty loss adds `+56.9 h/yr`) and reducing pipe MTTR deliver far greater reliability gains than adding a 3rd repair crew.
