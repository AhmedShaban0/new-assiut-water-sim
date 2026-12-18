# Master Assumptions List (Final)

Every parameter in the New Assiut Water Network project that is **not** a published measurement in the source documents is declared below with its exact value, code location, and engineering basis. No unpublished figure is presented as a measured fact.

## 1. Geographic & Network Geometry Assumptions
| Parameter | Value | Location | Basis |
|---|---|---|---|
| Nile intake schematic point | `(27.2107, 31.1891)`, elev `55.0 m` | `design/design_v27-final.json` -> `intake` | Schematic east-bank shoreline point north of the Assiut concrete bridge. Exact coordinates are unpublished; Chemonics/USAID (Jan 2013) places the raw-water station on the east bank north of the concrete bridge with an 800 mm, 22 km raw main. |
| Raw-main route polyline | Straight schematic line `INTAKE -> PLANT` | `web/scripts/derive.mjs` | Documented length is 22 km (Chemonics/USAID, Jan 2013); street-level route is unpublished. |
| 53 traced area polygons | `boundary_status: "pdf_traced"` | `web/src/data/real_areas.json` | Traced from `assiut_water_project_v38.pdf`; labelled traced throughout UI. |
| 10 no-boundary areas | `boundary_status: "no_published_boundary"` | `web/src/data/real_areas.json` | Rendered as labelled points marked "no published boundary"; no invented polygons. |
| 13 unlinked real areas allocation | `pop = 0`, `q_avg = 0.00 L/s`, `q_ph = 0.00 L/s`; mapped to nearest linked area in same hayy for feeder/trunk/zone/elevation | `design/area_feeder_zone_mapping.csv` | Zero-invention allocation rule: source census publishes no independent population/demand for these 13 sub-areas; their demand is already counted in parent hayy districts so totals stay 85,344 / 221.28 L/s. |
| `T-Z1` drawing offset | 120 m NE of `T-RH` on 104 m Al-Rehab plateau | `design/design_v27-final.json` -> `tanks[T-Z1]` | Design places `T-Z1` at the Al-Rehab site; 120 m offset is a drawing rule so structures do not overlap. |
| Building heights (3D map) | `6.0 m` uniform | `web/src/scene/mapSceneBuilder.ts` | Microsoft ML Footprints carry no height tags. |

## 2. Stochastic Demand & Reliability Assumptions (`simulation/model.py`)
| Parameter | Value | Basis |
|---|---|---|
| `break_rate_ductile_per_km_yr` | `0.095` breaks/km/yr | 9.5 breaks/100 km/yr for ductile iron from 1992–93 NRC Canada municipal water main survey. |
| `break_rate_pe_per_km_yr` | `0.007` breaks/km/yr | 0.7 breaks/100 km/yr for PVC in same NRC survey, used as proxy for PE100. |
| `break_repair_mean_h` | `6.0 h` (exponential) | Typical 4–12 h municipal main repair duration. |
| `n_repair_crews` | `2` crews | Assumed utility field maintenance staffing (M/M/2 queue). |
| `pump_mttf_h` / `pump_mttr_h` | `4,000 h` / `8.0 h` | No pump maintenance log in design; standard municipal centrifugal pump assumption. |
| `plant_mtbf_h` / `plant_mttr_h` | `1,500 h` / `5.0 h` | Equipment-only plant outages assuming 24 h standby generation covers grid power outages; no-generation sensitivity tests uniform `4–16 h` recorded power outage range. |
| `day_factor_sd` / `clip` | `sd = 0.12`, clipped `(0.80, 1.35)` | Design specifies `kmax = 1.3` max-day factor without a probability distribution. |
| `hour_noise_sigma` | `0.10` (lognormal, mean 1.0) | Independent hourly demand fluctuation around deterministic diurnal curve. |
| `tank_depth_m` | `4.0 m` (`3.0 m` for `T-RE`) | Design specifies volumes only; depth sets cylindrical head/level mapping. |
| `dead_storage_frac` | `0.02` (+ `108 m3` fire reserve) | 2% bottom sediment/vortex allowance above fire reserve. |
| `tz1_outlet_ls` | `68.0 L/s` | Assumed 2x `FEED-01` peak for `T-Z1` gravity discharge through `PRV-06`. |
| `pump_shutoff_factor` | `1.30` (`H0 = 1.30 * H_design`) | Standard centrifugal pump parabolic curve calibration from single duty point. |

## 3. Tank, Valve & Pump Control Assumptions (Phases 5 & 6)
| Parameter | Value | Basis |
|---|---|---|
| `T-Z1` peak-shaving dispatch | Discharges Zone 1 demand above mean (`52.7 L/s`) up to `68 L/s`; refills off-peak via `P-05` | Activates `T-Z1` (TWL 136 m -> PRV-06 124 m) in daily balancing (`14,000 m3` active storage across 5 tanks). |
| `valve_deadband_min_frac` | `0.25` (25% of tank capacity) | Minimum hysteresis band (`750 m3` for 3,000 m3 tanks, `500 m3` for 2,000 m3 `T-Z1`) preventing rapid inlet valve chatter. |
| `valve_close_frac` | `0.98` (98% full) | Standard high-level float/altitude shutoff with 2% freeboard. |
| `valve_min_open_h` / `valve_min_close_h` | `4.0 h` / `4.0 h` | Minimum valve dwell times (overridden at >=99.5% full or <=dead + 10% emergency low). |
| `pump_min_run_h` / `pump_min_stop_h` | `2.0 h` / `2.0 h` | Motor thermal protection for switched fill pump `P-05` (limits starts to ~1–2/day). |
| PRV operation (`PRV-02`..`PRV-06`) | Continuous pilot modulation (0 discrete cycles/yr) | Real hydraulic PRVs modulate continuously to downstream HGL setpoint. |

## 4. WNTR / EPANET 2.2 PDD Hydraulic Assumptions (`simulation/epanet_hydraulics.py`, Phase 9)
| Parameter | Value | Basis |
|---|---|---|
| `hazen_williams_C` | `130` | From `design/design_v27-final.json` (`params.criteria.C`). |
| `demand_model` | `PDD` (`P_req = 15.0 m`, `P_min = 0.0 m`, `exp = 0.5`) | EPANET 2.2 Pressure-Driven Demand matching the `1.50 bar` (~15.3 m) service floor and atmospheric cutoff. |
| `area_stub_length_m` / `dn_mm` | `100 m` / `DN250` | Undocumented internal distribution connection from each feeder outlet node to its served real area junctions. |
| `tank_init_level_frac` | `0.75` | 75% initial tank fill at hour 0 of 24-hour EPS run. |

## 5. Behavioural Agent Layer Assumptions (`simulation/agents.py`, Phase 10)
| Parameter | Value | Basis |
|---|---|---|
| `hh_storage_hours_of_mean_demand` | `4.0 h` of mean demand | Typical Egyptian urban residential rooftop/ground storage tank (~33 L/capita). |
| `hh_adoption_frac` | `0.65` (65% of residential areas) | Assumed share of residential buildings equipped with rooftop storage tanks. |
| `hh_refill_rate_frac_of_mean` | `0.35` (35% of mean demand/h) | Post-outage refill surge when pressurized service returns. |
| `n_tankers` / `tanker_capacity_m3` / `turnaround_h` | `4` tankers x `20 m3`, `2.0 h` turnaround (`40 m3/h` max fleet) | Assumed municipal emergency tanker fleet dispatched after >=2 consecutive shortage hours, prioritized by population. |
| `crew_mobilization_h` / `crew_priority_factor` | `+0.5 h` travel/mobilization; `0.85x` expedited factor on trunks & main pumps | Field dispatch latency plus priority overtime/pre-staged spares on primary transmission assets. |
