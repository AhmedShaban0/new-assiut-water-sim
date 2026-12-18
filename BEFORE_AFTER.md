# Before / After Engineering Reconciliation (Phase 0 vs Phase 11)

Every number in the **After (Phase 11)** column is read directly from `design/design_v27-final.json`, `simulation/results/results.json`, `simulation/results/epanet_comparison.md`, and `simulation/results/agent_comparison.md` (same 30 Monte Carlo seeds `1..30`).

| Metric | Phase 0 Baseline | Phase 11 Final | Phase | Reason for Change |
|---|---:|---:|---|---|
| City division (UI, design, simulation) | 11 DMAs / 50 districts | **63 real areas** + 11 physical feeders (`FEED-01`..`FEED-11`) | Phases 1, 8 | Unified to single official city division from `real_areas.json`; DMA removed as division |
| Total population | 85,344 | **85,344** | Preserved | Exact conservation verified across 63-area migration |
| Mean demand | 221.3 L/s (221.28) | **221.28 L/s (221.3)** | Preserved | Exact conservation verified across 63-area migration |
| Peak hourly demand | 517.7 L/s (517.77) | **517.77 L/s (517.7)** | Preserved | Exact conservation verified across 63-area migration |
| Plant capacity | 405 L/s (35,000 m3/day) | **405 L/s (35,000 m3/day)** | Preserved | Physical asset unchanged |
| Nile intake coordinates | Web `(27.2139, 31.15685)` / Design `(27.2157, 31.1674)` | **Single schematic `(27.2107, 31.1891)`** (east bank north of concrete bridge; unpublished) | Phase 2 | Both legacy points were wrong (Walidia west bank / mid-channel); unified to single design source |
| Raw-main length | Unsourced 18–20 km (`null` in pipe schedule) | **22 km** (Chemonics/USAID, Jan 2013) | Phase 2 | Cited documented source; removed unsourced 18–20 km |
| Effective daily-cycling storage | 13,000 m3 (of 15,750 m3 claimed) | **14,000 m3** (5 active tanks: T-G1, T-G2, T-RN, T-RH, T-Z1; 1,750 m3 isolated in T-E1/T-RE) | Phase 5 | Activated T-Z1 (2,000 m3) peak-shaving; documented T-E1 (TWL 97 m) & T-RE (no booster) physical isolation |
| T-RH inlet valve cycles / year | 2,603.2 /yr (7.1/day) | **1085.7 /yr (2.97/day)** | Phase 6 | Added 25% deadband + 4 h min open/close dwell times (-59% valve chatter) |
| T-RN inlet valve cycles / year | 936.0 /yr (2.6/day) | **894.0 /yr (2.45/day)** | Phase 6 | Added 25% deadband + 4 h min dwell times |
| T-Z1 inlet valve / P-05 cycles / year | 1.2 /yr (never cycled) | **388.0 /yr** (P-05: **518.9 /yr**) | Phases 5, 6 | T-Z1 now cycles daily (~1/day) with 2 h min run/stop on P-05 |
| PRV discrete cycles / year (`PRV-02`..`PRV-06`) | Unaudited | **0.0 /yr** (all 5 modulate continuously) | Phase 6 | Real pilot-operated PRVs hold HGL setpoint continuously |
| Mean shortage hours / year (Agents OFF) | 17.53 h/yr | **18.53 h/yr** (sd 21.3, med 10.0, max 92) | Phases 5, 6, 8 | Honest trade-off of widening T-RH deadband (240->750 m3) + 63-area migration |
| Mean unserved volume / year (Agents OFF) | 4,073.2 m3/yr | **4,288.3 m3/yr** | Phases 5, 6, 8 | Same physical deadband trade-off (Agents OFF) |
| Mean shortage / unserved (Agents ON, Phase 10) | Not modelled | **17.20 h/yr**, **2,429.5 m3/yr** (-43.3% unserved vs OFF) | Phase 10 | Household rooftop storage (1,264 m3/yr) + 4 water tankers (415 m3/yr) + crew dispatch |
| Mean pipe breaks / year | 3.50 /yr (24.4 h/yr) | **3.50 /yr (24.4 h/yr)** | Preserved | Identical physical pipe lengths & break rates across 16 segments |
| Minimum simulated pressure | -1.00 bar (unexplained sentinel) | **0.00 bar** (depressurized floor; min operating **0.14 bar**) | Phase 7 | Replaced `-1.0` code sentinel with physical `0.00 bar` depressurized state |
| Population capacity cliff (85k / 110k / 135k / 155k / 175k) | 16.3 / 39.2 / 615.4 / 2,243.2 / 4,058.1 h/yr (design claimed 175k) | **18.1 / 59.1 / 1291.6 / 3334.5 / 4707.8 h/yr** (175k claim deleted) | Phases 3, 11 | Refuted 175k growth claim removed everywhere; cliff remains 110,000–135,000 |
| Standby generation value (no-gen power outage) | 26.0 h/yr, 7,199 m3/yr | **28.0 h/yr, 8,125 m3/yr** | Phase 11 | Re-run on 63-area model with realistic valve deadband |
| Real EPANET 2.2 PDD hydraulics (24 h, 63 areas) | Not done | **Converged: 19,118.7 / 19,118.6 m3 (100.00%)**; coupled `FEED-04` 6 h break = **642.9 m3** shortage | Phase 9 | Built WNTR/EPANET PDD model from design file (`simulation/epanet/new_assiut_63areas.inp`) |
| Report reproducibility (`_v22.json`) | Broken (missing `_v22.json`) | **100% reproducible from repo alone** | Phase 4 | Removed `_v22.json` dependency; clean regeneration verified |
