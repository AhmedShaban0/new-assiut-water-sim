# Baseline Snapshot (Phase 0)

Generated directly from repository files on commit `20fd5c1` before any engineering changes.

## Sources Read
- `design/design_v27-final.json` (version `v27`)
- `simulation/results/results.json` (30 Monte Carlo replications x 8760 h, warmup 720 h)
- `web/src/data/real_areas.json` (63 real areas)
- `web/scripts/derive.mjs`

## Headline Numbers (from actual files)

| Metric | Value | Source |
|---|---:|---|
| Population (sum of 11 DMAs / 50 districts) | 85,344 / 85,344 | `design/design_v27-final.json` |
| Mean demand (sum of 11 DMAs / 50 districts) | 221.3 / 221.28 L/s | `design/design_v27-final.json` |
| Peak hourly demand (sum of 11 DMAs / 50 districts) | 517.7 / 517.77 L/s | `design/design_v27-final.json` |
| Plant capacity | 405 L/s (35,000 m3/day) | `design/design_v27-final.json` |
| Real areas in `real_areas.json` | 63 (53 `pdf_traced`, 10 `no_published_boundary`) | `web/src/data/real_areas.json` |
| Claimed total storage (7 tanks) | 15,750 m3 | `design/design_v27-final.json` |
| Effective daily storage (excluding T-Z1 2,000 + T-RE 750) | 13,000 m3 | `design/design_v27-final.json` + `simulation/report.md` |
| Mean shortage hours / year | 17.53 h/yr (sd 20.35, median 8.5, max 81) | `simulation/results/results.json` |
| Mean unserved volume / year | 4073.2 m3/yr (sd 5830.3) | `simulation/results/results.json` |
| Mean pipe breaks / year | 3.50 /yr (repair 24.4 h/yr) | `simulation/results/results.json` |
| Mean plant outage hours / year | 29.42 h/yr | `simulation/results/results.json` |
| T-RH inlet cycles / year | 2603.2 /yr | `simulation/results/results.json` |
| T-RN inlet cycles / year | 936.0 /yr | `simulation/results/results.json` |
| T-Z1 inlet cycles / year | 1.2 /yr | `simulation/results/results.json` |
| Design intake coordinates | (27.2157, 31.1674) | `design/design_v27-final.json` |
| Hardcoded web intake coordinates | (27.2139, 31.15685) | `web/scripts/derive.mjs` |
| Minimum simulated worst-customer pressure | -1.00 bar (all 11 DMAs hit -1.00 bar sentinel when isolated/hgl=0) | `simulation/results/results.json` |

## Worst-Customer Design Pressures (sorted ascending)

| DMA | Zone | p_worst (bar) | p_fire_worst (bar) | Sim min_pressure_worst (bar) | Sim h/yr < 1.5 bar |
|---|---:|---:|---:|---:|---:|
| DMA-06 | 2 | 1.70 | 1.54 | -1.00 | 8.10 |
| DMA-07 | 3 | 1.71 | 1.61 | -1.00 | 5.00 |
| DMA-01 | 1 | 1.74 | 1.53 | -1.00 | 6.57 |
| DMA-03 | 1 | 1.75 | 1.68 | -1.00 | 3.20 |
| DMA-04 | 2 | 1.80 | 1.71 | -1.00 | 6.53 |
| DMA-02 | 1 | 1.95 | 1.78 | -1.00 | 2.60 |
| DMA-05 | 2 | 1.95 | 1.85 | -1.00 | 4.23 |
| DMA-09 | 3 | 2.00 | 1.90 | -1.00 | 4.77 |
| DMA-11 | 3 | 2.03 | 1.74 | -1.00 | 4.13 |
| DMA-08 | 3 | 2.08 | 1.73 | -1.00 | 4.77 |
| DMA-10 | 3 | 2.81 | 2.36 | -1.00 | 5.60 |

## Population Growth Sensitivity (from `results.json`)

| Scenario | Shortage h/yr | Unserved m3/yr | Pressure h/yr < 1.5 bar |
|---|---:|---:|---:|
| pop 85344 | 16.3 | 4327 | 58 |
| pop 110000 | 39.2 | 12720 | 489 |
| pop 135000 | 615.4 | 182636 | 2987 |
| pop 155000 | 2243.2 | 832455 | 5645 |
| pop 175000 | 4058.1 | 1935977 | 7567 |

## Baseline Build / Run / Test Verification (Phase 0)
- `web`: `npm run check-data` PASS, `npm run typecheck` PASS, `npm test` 7/7 PASS, `npm run build` PASS.
- `simulation`: `python simulation/model.py` PASS (seed 1: 34 shortage h, 11,323.4 m3, 4 breaks), `unittest` 8/8 PASS.
- Note: `simulation/results/_v22.json` present = `False`.
