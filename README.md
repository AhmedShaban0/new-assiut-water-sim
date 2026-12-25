<div align="center">

<img src="docs/assets/hero_banner.png" alt="New Assiut Flow — Hydraulic-Stochastic Digital Twin Hero Banner" width="100%" />

<br/><br/>

# New Assiut Flow — Water Distribution Digital Twin (v27)

**Hydraulic–Stochastic Simulation · Multi-Agent Emergency Operations · Interactive 3D/2D Web Digital Twin**

*Graduation Project — Faculty of Computers and Artificial Intelligence, Sphinx University (2025–2026)*  
*Supervised by **Dr. Amr A. Hassanain** · Team Leader: **Ahmed Shaban Abdalla Mahfouz (`42510215`)***

<p align="center">
  <a href="https://ahmedshaban0.github.io/new-assiut-water-sim/">
    <img src="https://img.shields.io/badge/Live%203D%20Web%20Twin-Launch%20App-0EA5E9?style=for-the-badge&logo=vercel&logoColor=white" alt="Live 3D Web Twin" />
  </a>
  <a href="New_Assiut_Water_Digital_Twin_Documentation.pdf">
    <img src="https://img.shields.io/badge/Full%20Documentation-38%20Pages%20PDF-D99B52?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="Full PDF Documentation" />
  </a>
  <a href="New_Assiut_Water_Pitch_Deck.pptx">
    <img src="https://img.shields.io/badge/Pitch%20Deck-EN%20%2F%20AR%20PPTX-0B1B2E?style=for-the-badge&logo=microsoftpowerpoint&logoColor=white" alt="Pitch Deck" />
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Service%20Areas-61%20Official-0284C7?style=flat-square" />
  <img src="https://img.shields.io/badge/Population-85%2C344%20Residents-0D9488?style=flat-square" />
  <img src="https://img.shields.io/badge/Hydraulics-WNTR%20%2F%20EPANET%202.2%20PDD-1E3A8A?style=flat-square" />
  <img src="https://img.shields.io/badge/Stochastic-SimPy%20SHA--256%20MC-0E7490?style=flat-square" />
  <img src="https://img.shields.io/badge/Validation-13%2F14%20PASS%20(1%20Honest%20FAIL)-D97706?style=flat-square" />
  <img src="https://img.shields.io/badge/Automated%20Tests-34%2F34%20Passing-16A34A?style=flat-square" />
</p>

</div>

---

## Why This Project Exists

**New Assiut City** sits on the eastern desert plateau of Upper Egypt, serving **85,344 residents across 61 official residential, social-housing, industrial, and university areas** via a single **22 km DN800 raw-water main** from the Nile to a **405 L/s (35,000 m³/day)** treatment plant.

Because peak hourly demand (**517.77 L/s**) already exceeds continuous treatment plant output by **27.8%**, city-wide water security depends critically on active storage cycling (**14,000 m³** across 5 operational tanks), three hydraulic pressure zones (**HGL 124 / 136 / 148 m**), **N+1 pump redundancy**, and rapid emergency response during main breaks.

Conventional one-day deterministic spreadsheets report *"zero deficit"* while hiding:
- **11.50 ± 9.71 h/yr** of real stochastic outages (**2,001.1 m³/yr** unserved),
- A catastrophic **population capacity cliff between 110,000 and 135,000 residents** (**38.0 → 1,139.3 h/yr**), refuting legacy 175,000-resident growth claims,
- Severe **inlet valve chatter** on `T-RH` (**1,821.9 cycles/yr**) while leaving the 2,000 m³ Zone 1 tank (`T-Z1`) virtually idle, and
- Real-world trunk failures such as the documented **13 December DN500 ring-road main break** affecting 24 areas.

**New Assiut Flow** solves all four gaps in one open, 100% reproducible **Hydraulic–Stochastic Digital Twin**.

---

## End-to-End Architecture

<p align="center">
  <img src="docs/assets/architecture_pipeline.png" alt="New Assiut Flow Digital Twin Architecture Pipeline" width="100%" />
</p>

Every engineering report, Python simulation, and 3D Web Twin view derives directly from a **Single Source of Truth** (`design/design_v27-final.json` + `web/src/data/real_areas.json`):

1. **Authoritative Python Engine (`simulation/`):**
   - **WNTR / EPANET 2.2 PDD Hydraulics (`epanet_hydraulics.py`):** 24-hour Extended Period Simulation across all 61 official area junctions (`C = 130`, `P_req = 15 m`, `P_min = 0 m`) coupled directly to pipe-break isolation.
   - **SimPy Monte Carlo Core (`model.py`):** Independent deterministic **SHA-256 RNG streams** per stochastic process (`demand`, `plant`, per-pump-unit, per-pipe-segment), **720-hour warm-up** excluded from **8,760-hour** annual statistics, and elevation-first supply allocation with exact mass conservation (`err = 0.000000 m³`).
   - **Behavioural Agent Layer (`agents.py`):** Household rooftop storage tanks (`65%` adoption, `4 h` buffer, `+35%` post-outage refill surge), **4 emergency water tankers** (`20 m³` each, excluding universities with private onsite tanks), and `M/M/c` Haversine-routed repair crews (`25 km/h`).
2. **In-Browser TypeScript Simulation Port (`web/src/lib/browserSim.ts`):**
   - Mirrors `design_v27-final.json` (`kph = 1.8`, `v_max = 1.5 m/s`, `720 h` warm-up, single `108 m³` fire reserve on `PLANT`) so users can run live parameterized Monte Carlo scenarios directly on static **GitHub Pages** without needing a Python server.

---

## Data Sources & Physical Network

<p align="center">
  <img src="docs/assets/data_sources.png" alt="New Assiut Flow Data Sources and Physical Assets" width="100%" />
</p>

| Component | Verified Value | Provenance / File |
|---|---|---|
| **Service Areas & Population** | **61 official areas** · **85,344 residents** | `design/design_v27-final.json` & `web/src/data/real_areas.json` |
| **Mean / Peak Demand** | **221.28 L/s** (19,118.6 m³/day) · **517.77 L/s** peak (`kmax=1.30`, `kph=1.80`) | `design/design_v27-final.json` |
| **Nile Intake & Raw Main** | Schematic east-bank intake north of Assiut concrete bridge · **2×DN800, 22 km** | Chemonics / USAID (January 2013) |
| **Treatment Plant (`PLANT`)** | **405 L/s** (`35,000 m³/day`) · Clearwells `T-G1 + T-G2` (`6,000 m³`) | `design/design_v27-final.json` |
| **Pressure Zones (3 HGLs)** | **Zone 1:** `124 m` · **Zone 2:** `136 m` · **Zone 3:** `148 m` | `design/area_feeder_zone_mapping.csv` |
| **Storage Capacity** | **14,000 m³ active** (5 tanks: `T-G1`, `T-G2`, `T-RN`, `T-RH`, `T-Z1`) / `15,750 m³` installed (`T-E1` & `T-RE` physically isolated) | `design/design_v27-final.json` |
| **Pumps, PRVs & Standby Gen** | **5 N+1 pump groups** (`P-01..P-05`), **5 continuously modulating PRVs**, **24 h fuel N+1 generators** (`2×625 / 2×150 / 2×250 / 2×50 kVA`) | `design/design_v27-final.json` |
| **3D Geospatial Layers** | Esri World Imagery (`0.46–0.50 m`), Sentinel-2C (`2026-12-13`, `10 m`), **9,174 MS Buildings** (`6 m` assumed), **3,288 OSM Roads** (`671 km`) | `web/public/geo/README.md` |

<details>
<summary><b>View Cartographic Network Maps (Nile-to-City Overview & City Distribution Detail)</b></summary>
<br/>
<table>
  <tr>
    <td width="50%" align="center">
      <img src="maps/network_with_nile.png" alt="Regional Nile Intake to City Map" /><br/>
      <sub><b>Regional Overview:</b> Schematic East-Bank Nile Intake, 22 km DN800 Raw Main & New Assiut Plateau</sub>
    </td>
    <td width="50%" align="center">
      <img src="maps/network_city_detail.png" alt="City Distribution Network Detail" /><br/>
      <sub><b>City Detail:</b> Trunks (T1, M500, H900), 11 Physical Feeders, 7 Tanks & 5 PRVs</sub>
    </td>
  </tr>
</table>
</details>

---

## Interactive 3D/2D Web Digital Twin

<p align="center">
  <img src="docs/assets/web_platform_glance.png" alt="New Assiut Flow Web Platform at a Glance" width="100%" />
</p>

### Live Interface Gallery

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/assets/screenshots/landing.png" alt="Landing Page" /><br/>
      <sub><b>1. Landing Page:</b> Nile-to-Desert dark-glass hero, live KPIs & Dr. Amr A. Hassanain supervision card</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assets/screenshots/twin_3d_map.png" alt="3D GIS Twin Map" /><br/>
      <sub><b>2. 3D/2D GIS Operations:</b> 0.46 m satellite, 3D tanks, glowing trunks, 24 tankers & 288 citizens</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/assets/screenshots/dashboard_workspace.png" alt="10-Section Engineering Dashboard" /><br/>
      <sub><b>3. 10-Section Engineering Dashboard:</b> KPIs, 61 areas, control policies, Experiments A–J & CSV export</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assets/screenshots/dashboard_break13.png" alt="13 December Main Break Replay" /><br/>
      <sub><b>4. 13 Dec DN500 Break Replay:</b> Deterministic 5 h (1,054.5 m³) & 12 h (2,764.8 m³) impact across 24 areas</sub>
    </td>
  </tr>
</table>

---

## Key Verified Engineering Findings

### 1. Baseline Reliability, Multi-Agent Relief & Paired Attribution (30 Replications)

| Metric | Agents OFF (Baseline) | Agents ON (HH Tanks + 4 Tankers) | Key Insight |
|---|---:|---:|---|
| **Annual Shortage Hours** | **11.50 ± 9.71 h/yr** (`95% CI [7.88, 15.12]`) | **10.67 h/yr** (`95% CI [7.19, 14.15]`) | Disproves one-day "zero deficit" artefact |
| **Unserved Water Volume** | **2,001.1 m³/yr** | **992.3 m³/yr** (**−50.4%**) | `757.3 m³` rooftop tanks + `236.8 m³` tankers |
| **Volumetric Reliability** | **99.971%** | **99.986%** (`99.994%` in `exp_J`) | Out of ~6.98 million m³/yr total demand |
| **Paired Failure Attribution** | Pipe breaks: **+7.23 ± 1.57 h/yr** | Plant outages: **+4.23 ± 1.14 h/yr** | Single pumps: **0.00 ± 0.00 h/yr** (N+1 proven) |
| **Smart Hysteresis Control** | `T-RH` cycles: `1,821.9 → 1,084.1/yr` (**−40.5%**) | `T-Z1` cycles: `1.7 → 385.9/yr` | Zero-CapEx wear reduction; 5 PRVs = `0.0 flips/yr` |

### 2. Population Capacity Cliff & Experiments A–J

<table>
  <tr>
    <td width="50%" align="center">
      <img src="simulation/figures/fig4_sensitivity.png" alt="Sensitivity and Population Cliff" /><br/>
      <sub><b>Population Capacity Cliff:</b> 85.3k (11.5 h) → 110k (38.0 h) → 135k (1,139.3 h) → 175k (4,668.3 h/yr)</sub>
    </td>
    <td width="50%" align="center">
      <img src="simulation/figures/fig7_scenario_ci_comparison.png" alt="Experiments A-J 95% CIs" /><br/>
      <sub><b>Experiments A–J:</b> 15 structured stress scenarios with 95% Student-<i>t</i> confidence intervals</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>View More Simulation Figures (Tank Dynamics, Warm-Up, Hysteresis & MC Distributions)</b></summary>
<br/>
<table>
  <tr>
    <td width="50%" align="center">
      <img src="simulation/figures/fig1_tanks_7days.png" alt="7-Day Tank Storage Dynamics" /><br/>
      <sub>7-Day Active Tank Storage Profiles</sub>
    </td>
    <td width="50%" align="center">
      <img src="simulation/figures/fig_phase5_tanks_week.png" alt="Hysteresis Weekly Profile" /><br/>
      <sub>Smart Hysteresis & T-Z1 Peak-Shaving Weekly Profile</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="simulation/figures/fig2_warmup.png" alt="720-Hour Warm-up Verification" /><br/>
      <sub>720-Hour Warm-Up Stabilization Verification</sub>
    </td>
    <td width="50%" align="center">
      <img src="simulation/figures/fig6_mc_distributions.png" alt="Monte Carlo Distributions" /><br/>
      <sub>Monte Carlo Annual Distributions Across Scenarios</sub>
    </td>
  </tr>
</table>
</details>

### 3. Honest Verification & Validation (`13 / 14 PASS`, `1 Honest FAIL`)
- **Mass Conservation (`0.000000 m³` error):** Verified over 720-hour failure-free and 8,760-hour stochastic runs (`docs/VALIDATION_REPORT.md`).
- **Honest Failure Disclosed Openly:** In the 24-hour EPANET 2.2 PDD run, minimum customer pressure at `AREA-14` reaches **`14.68 m` (`1.44 bar`)** against the `15.30 m` (`1.50 bar`) design floor (and `1.29 bar` worst stochastic operating pressure at `AREA-11`). Rather than tuning parameters to hide this, we report it transparently and recommend field elevation verification and PRV setpoint trimming.
- **Automated Test Suite:** **23 / 23 Python tests PASS** (`simulation/test_model.py`) + **11 / 11 Web tests PASS** (`web/tests/core.test.ts`), enforced on every push to `main` via `.github/workflows/pages.yml` on Node.js 22.
- **Declared Assumptions:** Every unpublished parameter (intake GPS, pipe break rates, repair times, rooftop tank specs, 6 m building height, NRW folded into 200 L/cap/day gross demand) is explicitly documented in [`ASSUMPTIONS.md`](ASSUMPTIONS.md).

---

## Quick Start (Local Development & Reproducibility)

### 1. Run Python Hydraulic–Stochastic Suite
```bash
pip install -r simulation/requirements.txt
python simulation/model.py          # Single 1-year simulation (~1.5 s)
python simulation/validation.py     # 14 formal hydraulic/mass-balance checks (13/14 PASS)
python simulation/experiments.py    # 15 structured scenarios A–J with 95% CIs
python -m unittest discover -s simulation -p "test_*.py" -v   # 23/23 PASS
```

### 2. Run Interactive 3D/2D Web Digital Twin
```bash
cd web
npm ci
npm run check-data   # Zod schema validation against design_v27-final.json
npm run typecheck    # TypeScript strict check
npm test             # 11/11 Web unit tests PASS
npm run dev          # Local dev server (wired directly to Python SimPy)
npm run build        # Static production build for GitHub Pages
```

---

## Repository Structure

```text
├── design/
│   ├── design_v27-final.json                      # Single Source of Truth (61 areas, pipes, tanks, pumps, PRVs)
│   └── area_feeder_zone_mapping.csv               # Official area-to-feeder & pressure-zone mapping
├── simulation/
│   ├── model.py                                   # SimPy Monte Carlo engine (SHA-256 streams, elevation-first)
│   ├── epanet_hydraulics.py                       # WNTR / EPANET 2.2 PDD coupled hydraulic solver
│   ├── agents.py                                  # Household rooftop tanks, 4 water tankers, M/M/c crews
│   ├── break_13dec.py                             # 13 December DN500 break replay (5 h & 12 h)
│   ├── experiments.py / validation.py             # Scenarios A–J (95% CIs) + 14 formal checks
│   ├── control_policies.py / dispatch_policies.py # Hysteresis/Demand-Aware + FCFS/Priority/Nearest/Severity
│   ├── figures/ & results/                        # Generated plots & reproducible JSON/MD summaries
│   └── test_model.py                              # 23 automated Python unit tests
├── web/
│   ├── src/ui/                                    # LandingPage, TopBar, DashboardWorkspace, Break13DecPanel
│   ├── src/scene/                                 # TwinCanvas, mapSceneBuilder (3D/2D + tankers & citizens)
│   ├── src/lib/browserSim.ts                      # In-browser TypeScript simulation port for GitHub Pages
│   └── tests/core.test.ts                         # 11 automated Web unit tests
├── docs/
│   ├── assets/                                    # Hero banner, pipeline, data sources & live UI screenshots
│   ├── VALIDATION_REPORT.md                       # Formal 14-check validation report (13/14 PASS)
│   ├── FINAL_ENGINEERING_REPORT.md                # Full analytical engineering report
│   └── New_Assiut_Water_Digital_Twin_Documentation.pdf  # 38-page academic graduation documentation
├── New_Assiut_Water_Pitch_Deck.pptx               # 14-slide English Pitch Deck
├── New_Assiut_Water_Pitch_Deck_AR.pptx            # 14-slide Egyptian Arabic Pitch Deck (Dubai font)
├── ASSUMPTIONS.md / BEFORE_AFTER.md               # Transparent provenance & Phase 0 vs Final reconciliation
└── .github/workflows/pages.yml                    # Automated CI/CD (check-data, typecheck, test, deploy)
```

---

## Academic Supervision & Project Team

**Sphinx University — Faculty of Computers and Artificial Intelligence (2025–2026)**  
**Academic Supervisor:** **Dr. Amr A. Hassanain**

| # | Team Member | Role | University ID |
|---:|---|---|---|
| 1 | **Ahmed Shaban Abdalla Mahfouz** | **Team Leader** | `42510215` |
| 2 | Menaa Allah Ashraf Mostafa Ahmed | Team Member | `42510188` |
| 3 | Kermina Ashraf Said | Team Member | `42510313` |
| 4 | Youssef Hassan Mohamed | Team Member | `42510234` |
| 5 | Mohammed Raafat Abd El-Sabour | Team Member | `42510057` |
| 6 | Menna Samir Mohamed | Team Member | `42510387` |
| 7 | Mohamed Saad Allam | Team Member | `42510239` |
| 8 | Mariam Ali Abd El-Moaz | Team Member | `42510226` |
| 9 | Farida Mohammed Abdelrahm | Team Member | `42510231` |
| 10 | Mohamed Mahmoud Mohamed Abdelgaber | Team Member | `42510216` |
| 11 | Mariam Emad El Dein Haridy | Team Member | `42510194` |

---

<div align="center">
  <sub>Built with scientific transparency for New Assiut City · <a href="https://ahmedshaban0.github.io/new-assiut-water-sim/">Launch Live 3D Digital Twin</a></sub>
</div>
