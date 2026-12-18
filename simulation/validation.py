#!/usr/bin/env python3
"""
Phase 1 — Formal Verification & Validation Suite.

Validates:
1. WNTR / EPANET 2.2 PDD hydraulic connectivity, tank bounds, pump curves,
   pressures, single-pipe break isolation, and simultaneous failures.
2. SimPy mass balance, demand conservation, storage bounds, zero negative
   pressures, and exact 63-area totals.
3. SimPy determinism, reproducibility, boundary behavior, and failure/repair recovery.

Writes docs/VALIDATION_REPORT.md and simulation/results/validation_report.json.
"""

import json
import os
import sys

import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import epanet_hydraulics  # noqa: E402
import model  # noqa: E402


def run_validation_suite():
    checks = []

    def record(category, name, tested, expected, actual, passed, notes=""):
        checks.append(dict(
            category=category,
            name=name,
            tested=tested,
            expected=expected,
            actual=actual,
            status="PASS" if passed else "FAIL",
            notes=notes,
        ))

    # --- 1. Hydraulic Model Validation (WNTR / EPANET 2.2 PDD) ---
    wn, res = epanet_hydraulics.run_24h_pdd(write_inp=False)
    n_areas = len(model.AREAS)
    area_juncs = [n for n in wn.junction_name_list if n.startswith("AREA-")]
    record(
        "Hydraulic (WNTR/EPANET)",
        f"{n_areas} Service Areas Mapped",
        f"All {n_areas} official areas exist as EPANET junctions",
        f"{n_areas} AREA-* junctions",
        f"{len(area_juncs)} AREA-* junctions",
        len(area_juncs) == n_areas,
    )

    # Connectivity from RES_PLANT
    G = wn.to_graph().to_undirected()
    reachable = nx.node_connected_component(G, "RES_PLANT")
    unreach = [a for a in area_juncs if a not in reachable]
    record(
        "Hydraulic (WNTR/EPANET)",
        "Network Connectivity",
        f"All {n_areas} area junctions connected to RES_PLANT",
        "0 disconnected areas",
        f"{len(unreach)} disconnected areas",
        len(unreach) == 0,
    )

    # Tank level bounds over 24 h EPS
    p_df = res.node["pressure"]
    tank_ok = True
    tank_summary = []
    for tid in ("T-RN", "T-RH", "T-Z1"):
        t_obj = wn.get_node(tid)
        lvls = p_df[tid]  # pressure head at tank node equals water level in EPANET
        mn, mx = float(lvls.min()), float(lvls.max())
        ok = (mn >= t_obj.min_level - 0.05) and (mx <= t_obj.max_level + 0.05)
        tank_ok = tank_ok and ok
        tank_summary.append(f"{tid}:[{mn:.2f}..{mx:.2f}m]")
    record(
        "Hydraulic (WNTR/EPANET)",
        "Tank Level Bounds (24h EPS)",
        "All active tanks remain within [min_level, max_level=4.0 m]",
        "All tanks in [0.22, 4.00 m]",
        ", ".join(tank_summary),
        tank_ok,
    )

    # Pump curve monotonicity
    curve_ok = True
    for pid in model.PUMP_GROUPS:
        pts = wn.get_curve(f"CURVE_{pid}").points
        if not (pts[0][1] > pts[1][1] > pts[2][1] and pts[0][0] < pts[1][0] < pts[2][0]):
            curve_ok = False
    record(
        "Hydraulic (WNTR/EPANET)",
        "Pump Curves Monotonic",
        "All 5 pump head-flow curves strictly decrease with flow",
        "5/5 valid decreasing curves",
        f"{'5/5 valid' if curve_ok else 'invalid curve found'}",
        curve_ok,
    )

    # Minimum customer pressure checked against actual design floor (1.5 bar = 15.30 m head, Defect #18)
    min_area_p_m = float(p_df[area_juncs].min().min())
    min_area_p_bar = min_area_p_m / model.M_PER_BAR
    p_floor_bar = float(model.P["criteria"]["p_worst_customer_min_bar"])
    p_floor_m = p_floor_bar * model.M_PER_BAR
    worst_aid = str(p_df[area_juncs].min().idxmin())
    record(
        "Hydraulic (WNTR/EPANET)",
        "Minimum Customer Pressure vs Design Floor (24h EPS)",
        f"Minimum pressure across all {n_areas} areas over 24h PDD vs {p_floor_bar:.1f} bar design floor",
        f">= {p_floor_m:.2f} m ({p_floor_bar:.2f} bar)",
        f"{min_area_p_m:.2f} m ({min_area_p_bar:.2f} bar) at {worst_aid}",
        min_area_p_m >= p_floor_m,
    )

    # Single pipe break isolation + recalculation
    brk_single = epanet_hydraulics.run_coupled_break_scenario("FEED-04", break_start_h=6, repair_duration_h=6)
    record(
        "Hydraulic (WNTR/EPANET)",
        "Coupled Single Pipe Break (FEED-04, 6h)",
        "SimPy closes FEED-04 at h=6 and reopens at h=12 in EPANET PDD",
        "Shortage > 500 m3 on AREA-37/38/43",
        f"{brk_single['shortage_m3']:.1f} m3 across {sorted(brk_single['affected_areas'].keys())}",
        brk_single["shortage_m3"] > 500.0 and set(brk_single["affected_areas"].keys()) == {"AREA-37", "AREA-38", "AREA-43"},
    )

    # Simultaneous dual pipe break stress check
    wn_dual, res_dual = epanet_hydraulics.run_24h_pdd(broken_pipes=["FEED-04", "FEED-06"], write_inp=False)
    d_dual = res_dual.node["demand"]
    req_24 = sum(float(a["q_avg"]) / 1000.0 * sum(model.PROFILE) * 3600.0 for a in model.D["areas"])
    del_dual = sum(float(d_dual.loc[h * 3600, a["id"]]) * 3600.0 for h in range(24) for a in model.D["areas"] if a["q_avg"] > 0)
    short_dual = max(0.0, req_24 - del_dual)
    record(
        "Hydraulic (WNTR/EPANET)",
        "Simultaneous Dual Break (FEED-04 + FEED-06)",
        "Closing two feeders simultaneously produces larger hydraulic shortage than single break",
        "> single FEED-04 6h shortage (642.9 m3)",
        f"{short_dual:.1f} m3 over 24h",
        short_dual > brk_single["shortage_m3"],
    )

    # --- 2. Mass Balance & Physical Consistency (SimPy) ---
    m_nf = model.run_rep(1, hours=720, warmup=240, disable=("breaks", "pumps", "plant"))
    net_stor = m_nf["storage_end"] - m_nf["storage_start"]
    net_flow = m_nf["prod_m3"] - m_nf["supply_m3"]
    mb_err = abs(net_stor - net_flow)
    record(
        "Mass Balance (SimPy)",
        "System Water Mass Balance (No Failures)",
        "Total Inflow = Consumption + Storage Change over 720h",
        "|delta_storage - (prod - supply)| < 0.001 m3",
        f"err = {mb_err:.6f} m3 (prod={m_nf['prod_m3']:.1f}, supply={m_nf['supply_m3']:.1f}, dS={net_stor:.1f})",
        mb_err < 1e-3,
    )

    m_st = model.run_rep(1, hours=8760, warmup=720)
    dem_err = abs((m_st["supply_m3"] + m_st["shortage_m3"]) - m_st["demand_m3"])
    record(
        "Mass Balance (SimPy)",
        "Demand-Supply Conservation (Stochastic Year)",
        "supply_m3 + shortage_m3 == demand_m3 across 8,760h with breaks/outages",
        "Error < 0.001 m3",
        f"err = {dem_err:.6f} m3",
        dem_err < 1e-3,
    )

    tank_bounds_ok = all(
        (m_st["tank_min"][k] >= spec["dead"] - 1e-6 and m_st["tank_min"][k] <= spec["cap"] + 1e-6)
        for k, spec in model.TANKS.items()
    )
    record(
        "Physical Consistency (SimPy)",
        "Storage Bounds (Dead <= Level <= Capacity)",
        "No tank drops below dead storage or exceeds capacity over 8,760h",
        "All 6 tank containers within [dead, cap]",
        "All within bounds" if tank_bounds_ok else "Bound violated",
        tank_bounds_ok,
    )

    min_p_sim = min(m_st["area_min_pressure"].values())
    record(
        "Physical Consistency (SimPy)",
        "Zero Unexplained Negative Pressures",
        f"Minimum area pressure across all {n_areas} areas over 8,760h",
        ">= 0.00 bar (atmospheric depressurized floor)",
        f"{min_p_sim:.2f} bar",
        min_p_sim >= 0.0,
    )

    tot_pop = sum(a["pop"] for a in model.AREAS.values())
    tot_qavg = sum(a["q_avg"] for a in model.AREAS.values())
    record(
        "Physical Consistency (SimPy)",
        f"{n_areas}-Area Totals Conservation",
        "Population and mean demand match design source of truth exactly",
        "85,344 pop; 221.28 L/s",
        f"{tot_pop:,} pop; {tot_qavg:.2f} L/s",
        tot_pop == 85344 and abs(tot_qavg - 221.28) < 1e-6,
    )

    # --- 3. Simulation Verification ---
    r1 = model.run_rep(7, hours=720, warmup=240)
    r2 = model.run_rep(7, hours=720, warmup=240)
    det_ok = (r1["shortage_hours"] == r2["shortage_hours"]) and abs(r1["shortage_m3"] - r2["shortage_m3"]) < 1e-9
    record(
        "Simulation Verification",
        "Fixed-Seed Determinism & Reproducibility",
        "Two independent runs with seed=7 produce identical metrics",
        "Exact match (diff = 0)",
        f"short_h={r1['shortage_hours']} vs {r2['shortage_hours']}, m3={r1['shortage_m3']:.2f} vs {r2['shortage_m3']:.2f}",
        det_ok,
    )

    m_bnd = model.run_rep(1, hours=24, warmup=0)
    bnd_ok = m_bnd["hours_counted"] == 24 and m_bnd["demand_m3"] > 0
    record(
        "Simulation Verification",
        "Boundary Condition (24h, 0h warm-up)",
        "Minimal 24h horizon with zero warm-up completes cleanly",
        "hours_counted == 24, demand > 0",
        f"hours_counted={m_bnd['hours_counted']}, demand={m_bnd['demand_m3']:.1f} m3",
        bnd_ok,
    )

    n_pass = sum(1 for c in checks if c["status"] == "PASS")
    n_fail = len(checks) - n_pass

    payload = {
        "total_checks": len(checks),
        "passed": n_pass,
        "failed": n_fail,
        "all_passed": n_fail == 0,
        "checks": checks,
    }
    json_out = os.path.join(HERE, "results", "validation_report.json")
    with open(json_out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    md_lines = [
        "# Phase 1 — Formal Verification & Validation Report",
        "",
        f"**Summary:** **{n_pass} / {len(checks)} PASSED** (`{n_fail}` failed). Generated directly by `simulation/validation.py`.",
        "",
        "| Category | Test Name | What Is Tested | Expected | Actual Result | Status |",
        "|---|---|---|---|---|---|",
    ]
    for c in checks:
        md_lines.append(
            f"| {c['category']} | {c['name']} | {c['tested']} | {c['expected']} | {c['actual']} | **{c['status']}** |"
        )
    md_lines += [
        "",
        "## Discrepancy Note: EPANET PDD vs Simplified HGL Approximation",
        "- Zone 1 (`PRV-02`/`PRV-06` controlled at 124 m HGL) agrees within `-0.02` to `+0.08 bar`.",
        "- Zones 2 & 3 run `+0.90` to `+1.28 bar` higher in EPANET at peak hour because pumps `P-02`/`P-03`/`P-04` operate left of design duty on their `H = H0 - aQ²` curve plus dynamic tank water level (`~3 m` above invert). Both models are preserved without forcing artificial agreement.",
        "",
        "## Leakage Accounting Note",
        "- Physical pipe leakage is not separately metered in the source design (`design_v27-final.json`); total demand `221.28 L/s` (`200 L/capita/day` + institutional) is gross demand including non-revenue water. Thus explicit `Leakage = 0 m3` in the closed mass balance (`Inflow = Supply + dStorage`), declared transparently.",
        "",
    ]
    md_out = os.path.join(REPO_ROOT, "docs", "VALIDATION_REPORT.md")
    with open(md_out, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    print(f"[validation] {n_pass}/{len(checks)} checks PASSED. Wrote {md_out} and {json_out}")
    return payload


if __name__ == "__main__":
    res = run_validation_suite()
    if not res["all_passed"]:
        sys.exit(1)
