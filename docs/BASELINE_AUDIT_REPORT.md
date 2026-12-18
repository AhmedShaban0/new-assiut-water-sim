# Phase 0 — Repository Audit & Baseline Report

**Branch:** `engineering/consistency-overhaul`  
**Audit Commit:** `3fb7c8f`  
**Source of Truth:** `design/design_v27-final.json` (version `v27`, migrated to 63 official areas + 11 physical feeders)

---

## 1. Current Architecture
- **Single Source of Truth (`design/design_v27-final.json`)**: Contains plant (`405 L/s`, `35,000 m³/day`), schematic east-bank Nile intake (`27.2107, 31.1891`, 22 km 800 mm raw main per Chemonics/USAID Jan 2013), 7 tanks (`15,750 m³` installed; `14,000 m³` active daily-cycling across 5 tanks + `1,750 m³` isolated emergency reserves), 5 N+1 pump groups (`P-01`..`P-05`), 5 continuously modulating PRVs (`PRV-02`..`PRV-06`), 16 pipe segments (5 trunks + 11 physical feeders `FEED-01`..`FEED-11`), and all **63 real service areas** (`85,344` population, `221.28 L/s` mean demand, `517.77 L/s` peak-hour demand).
- **Simulation Engine (`simulation/`)**:
  - `model.py`: Hourly SimPy discrete-event engine (`8,760 h` + `720 h` warm-up) operating natively on the 63 real areas and 11 physical feeders, with `T-Z1` peak-shaving, 25% valve deadband + 4 h dwell times, 2 h pump min run/stop, and `0.00 bar` depressurized floor.
  - `epanet_hydraulics.py`: WNTR/EPANET 2.2 Pressure-Driven Demand (PDD) model on all 63 areas (`epanet/new_assiut_63areas.inp`), converging at 100.00% 24 h delivery (`19,118.7 / 19,118.6 m³`) and coupled to SimPy pipe-break controls.
  - `agents.py`: Behavioural agent layer (household rooftop storage + post-outage refill surge, 4-tanker emergency fleet, crew mobilization/priority factor).
  - `run_all.py`, `attribution.py`, `export_series.py`, `run_custom.py`, `make_report.py`: 30-seed Monte Carlo, sensitivities, paired attribution, timeseries JSON export, live custom simulation CLI, and report generation.
- **Web Twin (`web/`)**:
  - React 19 + TypeScript + Vite + MapLibre GL + Three.js (`TwinCanvas.tsx`, `mapSceneBuilder.ts`) with Esri World Imagery up to zoom 19 (`0.46 m/px`), 3D/2D morph, X-Ray mode, 63-area search/selection, incident slow-mo, and 3D road-routed tankers + walking citizen agents.
  - Backend bridge in `web/vite.config.ts` (`POST /api/simulate` & `GET /api/simulate/:id`) spawning `.venv/Scripts/python.exe simulation/run_custom.py`.
  - Current UI overlays (`OverviewOverlay.tsx`, `OperationsOverlay.tsx`, `AnalyticsOverlay.tsx`, `SimulationModal.tsx`) provide map overlays, basic sensitivity bars, and a parameter modal.

## 2. Current Baseline Metrics (30-Year Monte Carlo, Seeds 1–30)
- **Population / Mean / Peak**: `85,344` / `221.28 L/s` / `517.77 L/s`
- **Shortage Hours (Agents OFF / ON)**: `18.53 h/yr` (SD `21.3`) / `17.20 h/yr`
- **Unserved Volume (Agents OFF / ON)**: `4,288.3 m³/yr` / `2,429.5 m³/yr` (`-43.3%`)
- **Pipe Breaks**: `3.50 /yr` (`24.4 h/yr` repair)
- **Valve Cycles**: `T-RH 1,085.7/yr`, `T-RN 894.0/yr`, `T-Z1 388.0/yr`, PRVs `0.0/yr`
- **Existing Automated Tests**: `14/14` Python `unittest` tests + `7/7` Web `node:test` tests + `tsc --noEmit` + `vite build`.

## 3. Identified Missing Capabilities (Scope of Phases 1–8)
1. **Formal Automated Validation Suite (Phase 1)**: Consolidated hydraulic connectivity, mass balance (with explicit leakage/storage/consumption accounting), simultaneous failure stress checks, and structured `docs/VALIDATION_REPORT.md`.
2. **Multi-Policy Repair Dispatching & Queueing Analysis (Phase 2)**: Comparing FCFS, Priority-Based, Nearest-Available-Crew (using Haversine distance from depot/plant to asset coordinates), and Severity-Based dispatching with queue length, wait time, response time, crew utilization, and delayed-repair shortage metrics.
3. **Smart Control Policy Comparison Framework (Phase 3)**: Side-by-side same-seed evaluation of Legacy Control vs Hysteresis/Deadband Control vs Demand-Aware / Threshold Control across tanks, pumps, and PRVs (including energy proxy where pump head & flow support it).
4. **Structured Reproducible Experiment Suite A–J (Phase 4)**: Single unified `simulation/experiments.py` runner executing Experiments A–J with fixed seeds and saving machine-readable `simulation/results/experiments.json` for dashboard consumption.
5. **Statistical & Reliability Analysis (Phase 5)**: 95% confidence intervals, percentiles (P5/P25/P50/P75/P95), MTBF, MTTR, service continuity, area-level reliability rankings, and statistical comparison charts (`simulation/results/reliability_stats.json`).
6. **Full Interactive Analytics Dashboard in Web Twin (Phase 6)**: Dedicated multi-section Dashboard workspace (Overview KPIs, 63-Area Interactive Analytics & Rankings, Time-Series & Distribution Charts, Scenario Comparison, Experiments A–J Explorer, Reliability & CIs, Interactive Simulation Controls with dispatch/control/tanker options, Run History Explorer, and CSV Export) connected 100% to real simulation JSON and `/api/simulate`.
7. **Comprehensive Engineering Report & Final QA (Phases 7–8)**: Data-driven `docs/FINAL_ENGINEERING_REPORT.md` plus expanded backend, frontend, and end-to-end API integration tests.

## 4. Integration Risks & Mitigations
- **WebGL Draw-Call Budget (`<= 40`)**: Dashboard renders as a clean React workspace tab without adding Three.js draw calls; 2D/3D Web Twin remains untouched and fast.
- **Schema & API Compatibility**: Extend `run_custom.py` with optional parameters (`dispatch_policy`, `control_policy`, `enable_agents`, `n_tankers`) keeping full backward compatibility with existing defaults and Zod schemas.
- **Simulation Runtime**: Use 30-seed Monte Carlo for baseline/reliability and 10–30 paired seeds for multi-experiment matrices with fixed seeds so every run is deterministic and fast to reproduce.
