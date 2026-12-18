# Phase 1 — Formal Verification & Validation Report

**Summary:** **13 / 14 PASSED** (`1` failed). Generated directly by `simulation/validation.py`.

| Category | Test Name | What Is Tested | Expected | Actual Result | Status |
|---|---|---|---|---|---|
| Hydraulic (WNTR/EPANET) | 63 Service Areas Mapped | All 63 official areas exist as EPANET junctions | 63 AREA-* junctions | 63 AREA-* junctions | **PASS** |
| Hydraulic (WNTR/EPANET) | Network Connectivity | All 63 area junctions connected to RES_PLANT | 0 disconnected areas | 0 disconnected areas | **PASS** |
| Hydraulic (WNTR/EPANET) | Tank Level Bounds (24h EPS) | All active tanks remain within [min_level, max_level=4.0 m] | All tanks in [0.22, 4.00 m] | T-RN:[3.00..4.00m], T-RH:[3.00..4.00m], T-Z1:[3.00..4.00m] | **PASS** |
| Hydraulic (WNTR/EPANET) | Pump Curves Monotonic | All 5 pump head-flow curves strictly decrease with flow | 5/5 valid decreasing curves | 5/5 valid | **PASS** |
| Hydraulic (WNTR/EPANET) | Minimum Customer Pressure vs Design Floor (24h EPS) | Minimum pressure across all 63 areas over 24h PDD vs 1.5 bar design floor | >= 15.30 m (1.50 bar) | 14.68 m (1.44 bar) at AREA-14 | **FAIL** |
| Hydraulic (WNTR/EPANET) | Coupled Single Pipe Break (FEED-04, 6h) | SimPy closes FEED-04 at h=6 and reopens at h=12 in EPANET PDD | Shortage > 500 m3 on AREA-37/38/43 | 642.9 m3 across ['AREA-37', 'AREA-38', 'AREA-43'] | **PASS** |
| Hydraulic (WNTR/EPANET) | Simultaneous Dual Break (FEED-04 + FEED-06) | Closing two feeders simultaneously produces larger hydraulic shortage than single break | > single FEED-04 6h shortage (642.9 m3) | 4044.4 m3 over 24h | **PASS** |
| Mass Balance (SimPy) | System Water Mass Balance (No Failures) | Total Inflow = Consumption + Storage Change over 720h | |delta_storage - (prod - supply)| < 0.001 m3 | err = 0.000000 m3 (prod=579364.8, supply=578296.4, dS=1068.5) | **PASS** |
| Mass Balance (SimPy) | Demand-Supply Conservation (Stochastic Year) | supply_m3 + shortage_m3 == demand_m3 across 8,760h with breaks/outages | Error < 0.001 m3 | err = 0.000000 m3 | **PASS** |
| Physical Consistency (SimPy) | Storage Bounds (Dead <= Level <= Capacity) | No tank drops below dead storage or exceeds capacity over 8,760h | All 6 tank containers within [dead, cap] | All within bounds | **PASS** |
| Physical Consistency (SimPy) | Zero Unexplained Negative Pressures | Minimum area pressure across all 63 areas over 8,760h | >= 0.00 bar (atmospheric depressurized floor) | 0.00 bar | **PASS** |
| Physical Consistency (SimPy) | 63-Area Totals Conservation | Population and mean demand match design source of truth exactly | 85,344 pop; 221.28 L/s | 85,344 pop; 221.28 L/s | **PASS** |
| Simulation Verification | Fixed-Seed Determinism & Reproducibility | Two independent runs with seed=7 produce identical metrics | Exact match (diff = 0) | short_h=0 vs 0, m3=0.00 vs 0.00 | **PASS** |
| Simulation Verification | Boundary Condition (24h, 0h warm-up) | Minimal 24h horizon with zero warm-up completes cleanly | hours_counted == 24, demand > 0 | hours_counted=24, demand=18943.7 m3 | **PASS** |

## Discrepancy Note: EPANET PDD vs Simplified HGL Approximation
- Zone 1 (`PRV-02`/`PRV-06` controlled at 124 m HGL) agrees within `-0.02` to `+0.08 bar`.
- Zones 2 & 3 run `+0.90` to `+1.28 bar` higher in EPANET at peak hour because pumps `P-02`/`P-03`/`P-04` operate left of design duty on their `H = H0 - aQ²` curve plus dynamic tank water level (`~3 m` above invert). Both models are preserved without forcing artificial agreement.

## Leakage Accounting Note
- Physical pipe leakage is not separately metered in the source design (`design_v27-final.json`); total demand `221.28 L/s` (`200 L/capita/day` + institutional) is gross demand including non-revenue water. Thus explicit `Leakage = 0 m3` in the closed mass balance (`Inflow = Supply + dStorage`), declared transparently.
