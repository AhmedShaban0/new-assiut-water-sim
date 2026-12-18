# New Assiut Water Network - project bundle (v27)

Everything needed to continue this project in an IDE. Unzip, then read this file.

## What is inside

| Path | What it is |
|---|---|
| `design/design_v27-final.json` | The design of record. Every number in the documents comes from this file. |
| `docs/New_Assiut_Water_Implementation_Plan.md` | The full implementation plan: design basis, feeder and pipe schedules, PRVs, pumps, storage, simulation layer, queueing, inventory, generation, staged build plan. |
| `maps/network_with_nile.png` | Overview drawing: Nile intake, raw main, trunks, and the 11 physical feeders. |
| `maps/network_city_detail.png` | City detail of the same network. |
| `simulation/` | The SimPy model, the Monte Carlo driver, the attribution run, the report generator, results and figures. See `simulation/README.md`. Reads `design/design_v27-final.json` directly (single source of truth). |
| `Antigravity_Master_Prompt.md` | The prompt to give the coding agent. Read it first, then hand the repository to the agent. |
| `New_Assiut_Web_Twin_Spec.md` | The full web specification the prompt implements: data contracts, scene, the 3D-to-2D morph, theme tokens, panels, acceptance criteria, data gaps. |
| `web/` | The web application. `web/public/geo/` is already populated with the base map and the city vectors; everything else is built from the prompt. |

## Building the web app

The folders exist and `web/public/geo/` is already filled, so nothing needs moving. In the repository root, give the coding agent one instruction:

```
Read Antigravity_Master_Prompt.md and New_Assiut_Web_Twin_Spec.md in the repo root. Build the app in web/ exactly as the prompt specifies, following the eight build steps in order. At the end, report which acceptance criteria pass and anything you could not verify. Do not modify design/, simulation/, maps/ or docs/.
```

Then `cd web && npm install && npm run dev`.

The app must build and run with none of the geo assets present (it falls back to a schematic ground and elevation columns), so a missing file never leaves a blank canvas.

## The base map and the city vectors

`web/public/geo/README.md` carries the detail. In short:

- **Imagery**: Esri World Imagery, sub-metre, a mosaic of two acquisitions split by a clean north-south seam at longitude 31.2885: west of it 2025-09-29 GeoEye-1 at 0.46 m, east of it 2024-01-13 WorldView-2 at 0.50 m. Dates were read from Esri's own metadata at 256 sample points. The sidecar carries both and the app shows the range.
- **Newest option**: Copernicus Sentinel-2C of 2026-12-13 at 10 m, an optional layer. It is about 2.5 years newer than the eastern Esri tiles but shows built-up extent only, not streets.
- **Buildings**: Microsoft Global ML Building Footprints, 9,174 polygons covering all 50 districts. OSM buildings are unusable here (861 in the whole box, 23 districts with none). None of the 9,174 carries a height tag, so every building is drawn at an assumed 6 m and the app says so.
- **Roads**: OpenStreetMap, 3,288 ways, 671 km.
- **Licences**: the Esri imagery is not open data and needs its attribution; it is fine for this university project, and for any public or commercial use the Sentinel-2 layer replaces it. Sentinel-2, the footprints and the roads are all open (Copernicus, ODbL).

Google Earth Engine is not used. It would need a Google Cloud project with billing, the Earth Engine API enabled and a one-time registration, and it hosts Sentinel-2 and Landsat, not sub-metre imagery, so it would not have produced a sharper picture.

## Architecture: Python Engine vs Browser Port

- **Authoritative Python Engine (`simulation/model.py` + `simulation/epanet_hydraulics.py`):** SimPy discrete-event failure/repair/tank simulation with independent deterministic SHA-256 RNG streams (`demand`, `plant`, per-pump-unit, per-pipe-segment), 720-hour warm-up excluded from counted 8,760-hour statistics, elevation-aware per-area hydraulic allocation, and WNTR/EPANET 2.2 Pressure-Driven Demand (PDD) hydraulics.
- **In-Browser TypeScript Port (`web/src/lib/browserSim.ts`):** Used on static GitHub Pages when no Python backend is running. Shares design parameters (`design/design_v27-final.json`), diurnal profile (`kph=1.8`), `v_max=1.5 m/s`, tank geometry (`T-G1`/`T-G2` clearwell, elevated `T-Z1` 132–136 m), single `108 m³` fire reserve on `PLANT`, per-material break rates, and 720-hour warm-up. Explicitly labelled in the UI as the browser TypeScript port (not Python SimPy).

## Running the simulation

```
cd simulation
pip install -r requirements.txt
python model.py        # one simulated year, ~1.5 s
python run_all.py      # 30 replications + sensitivities, ~10-15 min
python attribution.py  # 30-seed paired attribution (independent RNG streams)
python experiments.py  # 15 structured scenarios A-J with 95% CIs
python validation.py   # 14 formal hydraulic/mass-balance/SimPy checks
```

Seeds are fixed and derived deterministically per stochastic process via SHA-256, so every rerun reproduces identical numbers and paired scenarios share identical failure realizations.

## The design in one paragraph

85,344 people across 63 real areas (`web/src/data/real_areas.json`; 53 PDF-traced boundaries, 10 without published boundaries) in three pressure zones (HGL 124 / 136 / 148 m), served by a 405 L/s plant fed from a schematic east-bank Nile intake north of the Assiut concrete bridge (exact coordinates unpublished) through an 800 mm raw main of 22 km (Chemonics/USAID, January 2013). Eleven physical feeders (`FEED-01`..`FEED-11`, DN200–DN400) supply the 63 areas (`design/area_feeder_zone_mapping.csv`). Five continuously modulating PRVs, five N+1 pump groups, 14,000 m3 of active daily-cycling storage (5 active tanks out of 15,750 m3 installed across 7 tanks), fire flow 15 L/s for two hours, and full N+1 standby generation at all four pumping sites.

## What is settled

- **63 official service areas** (`web/src/data/real_areas.json`, 85,344 population, 221.28 L/s mean demand, 517.77 L/s peak) mapped to 11 physical feeders (`FEED-01`..`FEED-11`) and 3 pressure zones (HGL 124 / 136 / 148 m). Under feeder constraints, supply is allocated elevation-first (lowest `elev_max` to highest) with exact mass conservation (`err < 1e-9 m³`).
- **Real WNTR/EPANET 2.2 PDD 24-hour hydraulic model** (`simulation/epanet/new_assiut_63areas.inp`) coupled to SimPy pipe breaks (`simulation/results/epanet_comparison.md`) and the documented 13 December 500 mm main break replay (`simulation/break_13dec.py`: documented 5-hour repair primary + 12-hour extended sensitivity).
- **Agent layer** (`simulation/agents.py`) modelling household rooftop storage/refill, 4 emergency water tankers, and priority repair crew dispatch (`simulation/results/agent_comparison.md`).
- **Standby generation** sized on duty load with N+1 (2x625 / 2x150 / 2x250 / 2x50 kVA, 24-hour fuel).

## What is NOT settled — read before building on it

1. **Population growth cliff starts between 110,000 and 135,000.** The 405 L/s plant already falls short of the 517.7 L/s peak hour at 85,344 people and relies on storage to bridge peaks. Tested population scenarios on the 63-area model (10-year runs): 85,344 → **9.5 h/yr** (30-rep baseline: **11.5 h/yr**); 110,000 → **38.0 h/yr**; 135,000 → **1,139.3 h/yr**; 155,000 → **3,227.2 h/yr**; 175,000 → **4,668.3 h/yr**.
2. **"No deficit" was a one-day artefact.** Over 30 simulated years (Agents OFF, single system-level 108 m³ fire reserve on `PLANT`, independent RNG streams): **11.5 ± 9.7 h/yr** shortage on average (**2,001 m³/yr** unserved, 99.971% volumetric reliability). With Agents ON (household rooftop storage + 4 water tankers + crew dispatch): **10.67 h/yr**, **992.3 m³/yr** unserved (**-50.4%** unserved volume).
3. **Validation status: 13 / 14 PASS, 1 honest FAIL (`docs/VALIDATION_REPORT.md`).** All mass-balance, connectivity, storage-bound, and determinism checks pass (`0.000000 m³` mass-balance error). The 24-hour EPANET PDD minimum customer pressure check **honestly fails** against the 1.50 bar (`15.30 m`) design floor: `AREA-14` reaches `14.68 m` (`1.44 bar`) at peak hour (and stochastic SimPy worst operating pressure reaches `1.29 bar` at `AREA-11`).
4. **Valve & pump control stability.** Adding a 25% deadband and 4 h dwell times cuts `T-RH` inlet cycling by **40.5%** (from `1,821.9/yr` under legacy to **1,084.1/yr** under hysteresis, and `1,088.6/yr` / **-40.2%** under demand-aware) while activating `T-Z1` daily peak-shaving (`385.9 cycles/yr`). All 5 PRVs modulate continuously (**0 discrete cycles/yr**).
5. **Effective daily-cycling storage is 14,000 m³ (5 of 7 tanks), not 15,750 m³.** Five tanks cycle daily (`T-G1` 3,000 + `T-G2` 3,000 + `T-RN` 3,000 + `T-RH` 3,000 + `T-Z1` 2,000 = 14,000 m³). System fire reserve (`108 m³`) is allocated once on `PLANT` clearwell (`dead = 228 m³`); distribution tanks carry 2% sediment allowance only (`total dead = 423 m³`). Two tanks (`1,750 m³`) cannot cycle into distribution HGL (`T-E1` 1,000 m³ and `T-RE` 750 m³).
6. **True paired attribution (30 paired seeds, independent RNG streams):** Switching off pipe breaks reduces shortage by **7.2 ± 1.6 h/yr** (21/30 years lower, 0 higher); switching off plant outages reduces shortage by **4.2 ± 1.1 h/yr** (21/30 years lower, 0 higher); switching off pump unit failures changes shortage by **0.0 ± 0.0 h/yr** (0/30 years changed), proving N+1 pump redundancy. By contrast, losing a **duty** pump unit (`exp_C_pump_p01`) raises shortage to **68.4 h/yr** (`11,605 m³/yr`).
7. **Repair crew queueing interpretation:** At baseline failure rates (~2.9 pipe breaks/yr + ~30 pump unit repairs/yr across 2 crews), crew utilization is only `~1.3%` (`rho << 1`), so repair crews act as non-binding fixed capacity and priority/nearest/severity dispatch policies produce identical wait times.

## Assumptions that are not measurements

Break rate, repair time, pump and plant MTBF/MTTR, per-capita demand (`200 L/cap/day` gross including unmetered leakage), household rooftop tank parameters, tanker fleet parameters, and the 10-hour power-outage sensitivity are declared assumptions (`ASSUMPTIONS.md`), distinct from documented design parameters in `design/design_v27-final.json`.
