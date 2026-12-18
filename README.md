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

## Running the simulation

```
cd simulation
pip install simpy matplotlib numpy
python model.py        # one simulated year, ~1 s
python run_all.py      # 30 replications + sensitivities, ~110 s
python attribution.py  # paired attribution, ~60 s
python make_report.py  # regenerates report.md from results/results.json
```

Seeds are fixed, so a rerun reproduces the same numbers.

## The design in one paragraph

85,344 people across 63 real areas (`web/src/data/real_areas.json`; 53 PDF-traced boundaries, 10 without published boundaries) in three pressure zones (HGL 124 / 136 / 148 m), served by a 405 L/s plant fed from a schematic east-bank Nile intake north of the Assiut concrete bridge (exact coordinates unpublished) through an 800 mm raw main of 22 km (Chemonics/USAID, January 2013). Eleven physical feeders (`FEED-01`..`FEED-11`, DN200–DN400) supply the 63 areas (`design/area_feeder_zone_mapping.csv`). Five continuously modulating PRVs, five N+1 pump groups, 14,000 m3 of active daily-cycling storage (5 active tanks out of 15,750 m3 installed across 7 tanks), fire flow 15 L/s for two hours, and full N+1 standby generation at all four pumping sites.

## What is settled

- Zone cut on highest ground; worst-customer pressures 1.70–2.81 bar at design peak (1.53–2.36 bar fire case), zero negative pressures (`0.00 bar` depressurized floor during isolation/empty tank; `simulation/results/pressure_margins.md`).
- Real WNTR/EPANET 2.2 PDD 24-hour hydraulic model on all 63 areas (`simulation/epanet/new_assiut_63areas.inp`), converging at 100.00% delivery (`19,118.7 / 19,118.6 m3`) and coupled to SimPy pipe breaks (`simulation/results/epanet_comparison.md`).
- Agent layer (`simulation/agents.py`) modelling household rooftop storage/refill, 4 emergency water tankers, and priority repair crew dispatch (`simulation/results/agent_comparison.md`).
- Standby generation sized on duty load with N+1 (2x625 / 2x150 / 2x250 / 2x50 kVA, 24-hour fuel).

## What is NOT settled — read before building on it

1. **Population growth cliff starts between 110,000 and 135,000.** The 405 L/s plant already falls short of the 517.7 L/s peak hour at 85,344 people and relies on storage to bridge peaks. Tested population scenarios on the 63-area model (10-year runs): 85,344 -> 18.1 h/yr; 110,000 -> 59.1 h/yr; 135,000 -> 1,291.6 h/yr; 155,000 -> 3,334.5 h/yr; 175,000 -> 4,707.8 h/yr. The legacy average-demand growth claim has been removed from the design file.
2. **"No deficit" was a one-day artefact.** Over 30 simulated years (Agents OFF): **18.5 h/yr** shortage on average, **4,288 m3/yr** unserved (Agents ON with household rooftop storage + 4 water tankers + crew dispatch: **17.2 h/yr**, **2,429 m3/yr** unserved, -43.3%).
3. **Valve & pump control stability (Phase 6).** Adding a 25% deadband and 4 h dwell times reduced `T-RH` inlet cycling from 2,603/yr to **1,086/yr (2.97/day)**, `T-RN` to **894/yr**, `T-Z1` to **388/yr**, and all 5 PRVs modulate continuously (**0 discrete cycles/yr**).
4. **Effective daily-cycling storage is 14,000 m3 (5 of 7 tanks), not 15,750 m3.** With peak-shaving dispatch enabled on T-Z1 (2,000 m3, TWL 136 m -> PRV-06 124 m), five tanks cycle daily (T-G1 3,000 + T-G2 3,000 + T-RN 3,000 + T-RH 3,000 + T-Z1 2,000 = 14,000 m3, 0.73 days of average demand). Two tanks (1,750 m3) cannot cycle into the distribution HGL for physical reasons: T-E1 (1,000 m3, TWL 97 m < 124 m Zone 1 HGL; plant-site emergency reserve) and T-RE (750 m3, TWL 91 m; no booster pump in the design).
5. **The plant is the binding constraint**, not the mains: 405 L/s against a 517.7 L/s peak hour, so 112.7 L/s comes out of storage every peak hour.
6. **Pressure margins are thin in four feeder groups**: 1.70–1.75 bar at design peak worst-customer against the 1.50 bar floor (`simulation/results/pressure_margins.md`), with exact VFD/PRV trim fixes documented.
7. **Full reconciliation**: see `BASELINE.md`, `BEFORE_AFTER.md`, `ASSUMPTIONS.md`, and `design/area_feeder_zone_mapping.md`.

## What the simulation says the standby generation is worth

Running the recorded power outage (4–16 h, mean 10 h) with no standby generation gives **28.0 shortage hours/yr** and **8,125 m3/yr** unserved, against **18.5 h/yr** and **4,288 m3/yr** with standby generation (a savings of **9.5 h/yr** and **3,837 m3/yr**, confirmed by paired attribution: switching plant outages off moves the total by **-9.4 ± 4.2 h/yr**).

## Assumptions that are not measurements

Break rate, repair time, pump and plant MTBF/MTTR, per-capita demand, and the 10-hour outage duration are declared assumptions, labelled as such in the simulation report and the plan. The recorded outage itself is real; its duration was never measured.
