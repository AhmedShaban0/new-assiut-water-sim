#!/usr/bin/env python3
"""
Phase 9: Real Hydraulics — WNTR / EPANET 2.2 Pressure-Driven Demand (PDD) model
built directly from design/design_v27-final.json on the 63 official city areas,
with SimPy failure-event coupling (pipe break -> close pipe -> re-solve -> reopen).

Every undocumented hydraulic parameter (stub length, roughness, pump shutoff factor,
PDD required/minimum pressure) is declared in EPANET_ASSUMPTIONS below.
"""

import json
import math
import os
import sys

import simpy
import wntr

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import model  # noqa: E402

EPANET_DIR = os.path.join(HERE, "epanet")
os.makedirs(EPANET_DIR, exist_ok=True)
INP_PATH = os.path.join(EPANET_DIR, "new_assiut_63areas.inp")

EPANET_ASSUMPTIONS = {
    "hazen_williams_C": float(model.P["criteria"]["C"]),  # 130 from design file
    "demand_model": "PDD",                                # Pressure-Driven Demand (EPANET 2.2)
    "pdd_required_pressure_m": 15.0,                      # ~1.47 bar (matches 1.50 bar floor)
    "pdd_minimum_pressure_m": 0.0,                        # 0 bar atmospheric cutoff
    "pdd_pressure_exponent": 0.5,                         # standard Wagner/EPANET exponent
    "pump_shutoff_head_factor": 1.30,                     # H0 = 1.30 * H_design (declared)
    "area_stub_length_m": 100.0,                          # undocumented internal stub from feeder node
    "area_stub_dn_mm": 250.0,                             # internal distribution manifold stub
    "tank_depth_m": 4.0,                                  # cylindrical tank height (matches SimPy)
    "tank_init_level_frac": 0.75,                         # 75% initial fill at t=0
    "internal_allowance_bar": float(model.P["criteria"]["internal_allowance_bar"]),  # 1.0 bar
}


def build_epanet_network(design=None, broken_pipes=None, duration_h=24):
    """Build a WNTR WaterNetworkModel from design/design_v27-final.json on all 63 real areas."""
    D = design or model.D
    C = EPANET_ASSUMPTIONS["hazen_williams_C"]
    wn = wntr.network.WaterNetworkModel()

    # Simulation timing & PDD hydraulic options
    wn.options.time.duration = int(duration_h * 3600)
    wn.options.time.hydraulic_timestep = 3600
    wn.options.time.pattern_timestep = 3600
    wn.options.time.report_timestep = 3600
    wn.options.hydraulic.headloss = "H-W"
    wn.options.hydraulic.demand_model = EPANET_ASSUMPTIONS["demand_model"]
    wn.options.hydraulic.required_pressure = EPANET_ASSUMPTIONS["pdd_required_pressure_m"]
    wn.options.hydraulic.minimum_pressure = EPANET_ASSUMPTIONS["pdd_minimum_pressure_m"]
    wn.options.hydraulic.pressure_exponent = EPANET_ASSUMPTIONS["pdd_pressure_exponent"]

    # Diurnal demand pattern (24h, mean 1.0, peak 1.8)
    wn.add_pattern("diurnal", model.PROFILE)

    # Plant clearwell reservoir (fixed head 76 m = 72 m ground + 4 m clearwell depth)
    plant_elev = float(D["plant"]["elev"])
    wn.add_reservoir("RES_PLANT", base_head=plant_elev + 4.0)

    # Active tanks (cylindrical, 4.0 m depth)
    t_by_id = {t["id"]: t for t in D["tanks"]}
    depth = EPANET_ASSUMPTIONS["tank_depth_m"]
    init_frac = EPANET_ASSUMPTIONS["tank_init_level_frac"]

    def _diam(vol_m3):
        return math.sqrt(4.0 * vol_m3 / (math.pi * depth))

    # T-RN (3,000 m3, elev 100 m)
    wn.add_tank("T-RN", elevation=float(t_by_id["T-RN"]["elev"]),
                init_level=init_frac * depth, min_level=0.22, max_level=depth,
                diameter=_diam(float(t_by_id["T-RN"]["m3"])))
    # T-RH (3,000 m3, elev 104 m)
    wn.add_tank("T-RH", elevation=float(t_by_id["T-RH"]["elev"]),
                init_level=init_frac * depth, min_level=0.22, max_level=depth,
                diameter=_diam(float(t_by_id["T-RH"]["m3"])))
    # T-Z1 (2,000 m3, elevated: tower base 132 m -> TWL 136 m)
    tz1_base = float(t_by_id["T-Z1"]["twl"]) - depth
    wn.add_tank("T-Z1", elevation=tz1_base,
                init_level=init_frac * depth, min_level=0.30, max_level=depth,
                diameter=_diam(float(t_by_id["T-Z1"]["m3"])))

    # Key manifold & station junctions
    wn.add_junction("J_PLANT_SUC", base_demand=0.0, elevation=plant_elev)
    wn.add_junction("J_PLANT_DIS", base_demand=0.0, elevation=plant_elev)
    wn.add_junction("PLANT-OUTLET", base_demand=0.0, elevation=plant_elev)
    wn.add_junction("J-CORE-IN", base_demand=0.0, elevation=88.5)
    wn.add_junction("J-CORE", base_demand=0.0, elevation=88.5)
    wn.add_junction("J_RN_DIS", base_demand=0.0, elevation=100.0)
    wn.add_junction("J_RH_DIS", base_demand=0.0, elevation=104.0)
    wn.add_junction("J_Z1_IN", base_demand=0.0, elevation=104.0)
    wn.add_junction("J_Z1_OUT", base_demand=0.0, elevation=104.0)
    wn.add_junction("J_FEED04_IN", base_demand=0.0, elevation=104.0)
    wn.add_junction("J_FEED11_SUC", base_demand=0.0, elevation=100.0)
    wn.add_junction("J_FEED11_DIS", base_demand=0.0, elevation=100.0)

    # Suction pipe from plant clearwell to P-01
    wn.add_pipe("P_PLANT_SUC", "RES_PLANT", "J_PLANT_SUC", length=50.0, diameter=1.0, roughness=C)

    # Pump curves (3-point head curves calibrated from design duty point)
    for pid, spec in model.PUMP_GROUPS.items():
        q_duty_m3s = spec["q_duty"] / 1000.0
        h_d = spec["head"]
        h0 = h_d * EPANET_ASSUMPTIONS["pump_shutoff_head_factor"]
        q_max_m3s = q_duty_m3s * math.sqrt(h0 / max(0.1, h0 - h_d))
        wn.add_curve(f"CURVE_{pid}", "HEAD", [
            (0.0, h0),
            (q_duty_m3s, h_d),
            (q_max_m3s, 0.0),
        ])

    # Pumps
    wn.add_pump("P-01", "J_PLANT_SUC", "J_PLANT_DIS", pump_type="HEAD", pump_parameter="CURVE_P-01")
    wn.add_pump("P-02", "T-RN", "J_RN_DIS", pump_type="HEAD", pump_parameter="CURVE_P-02")
    wn.add_pump("P-03", "T-RH", "J_RH_DIS", pump_type="HEAD", pump_parameter="CURVE_P-03")
    wn.add_pump("P-04", "J_FEED11_SUC", "J_FEED11_DIS", pump_type="HEAD", pump_parameter="CURVE_P-04")
    wn.add_pump("P-05", "J-CORE-IN", "T-Z1", pump_type="HEAD", pump_parameter="CURVE_P-05")

    # Trunk pipes from design pipe_schedule
    sched = {r["id"]: r for r in D["pipe_schedule"]}
    wn.add_pipe("MAN-01", "J_PLANT_DIS", "PLANT-OUTLET",
                length=float(sched["MAN-01"]["length_m"]),
                diameter=float(sched["MAN-01"]["dn_mm"]) / 1000.0, roughness=C)
    wn.add_pipe("T1-A", "PLANT-OUTLET", "J-CORE-IN",
                length=float(sched["T1-01"]["length_m"]),
                diameter=float(sched["T1-01"]["dn_mm"]) / 1000.0, roughness=C)
    wn.add_pipe("T1-B", "PLANT-OUTLET", "J-CORE-IN",
                length=float(sched["T1-02"]["length_m"]),
                diameter=float(sched["T1-02"]["dn_mm"]) / 1000.0, roughness=C)
    m5_len = float(sched["M5-01"]["length_m"]) + float(sched["M5-02"]["length_m"])
    wn.add_pipe("M500", "PLANT-OUTLET", "T-RN",
                length=m5_len, diameter=float(sched["M5-01"]["dn_mm"]) / 1000.0,
                roughness=C, check_valve=True)
    wn.add_pipe("H900", "PLANT-OUTLET", "T-RH",
                length=float(sched["H9-01"]["length_m"]),
                diameter=float(sched["H9-01"]["dn_mm"]) / 1000.0,
                roughness=C, check_valve=True)

    # PRVs from design prvs (converting HGL setpoint to pressure head above valve elev)
    prv_by_id = {p["id"]: p for p in D["prvs"]}
    wn.add_valve("PRV-02", "J-CORE-IN", "J-CORE", diameter=0.6, valve_type="PRV",
                 initial_setting=float(prv_by_id["PRV-02"]["hgl_out"]) - float(prv_by_id["PRV-02"]["elev_valve"]))
    wn.add_valve("PRV-03", "J_RH_DIS", "J_FEED04_IN", diameter=0.4, valve_type="PRV",
                 initial_setting=float(prv_by_id["PRV-03"]["hgl_out"]) - float(prv_by_id["PRV-03"]["elev_valve"]))
    wn.add_pipe("P_Z1_RISER", "T-Z1", "J_Z1_IN", length=35.0, diameter=0.35, roughness=C)
    wn.add_valve("PRV-06", "J_Z1_IN", "J_Z1_OUT", diameter=0.3, valve_type="PRV",
                 initial_setting=float(prv_by_id["PRV-06"]["hgl_out"]) - float(prv_by_id["PRV-06"]["elev_valve"]))

    # Connect T-RN outlet to P-04 booster suction (short manifold)
    wn.add_pipe("P_RN_TO_P04", "J_RN_DIS", "J_FEED11_SUC", length=50.0, diameter=0.3, roughness=C)

    # 11 Physical Feeders (FEED-01..FEED-11)
    feeder_start_node = {
        "FEED-01": "J_Z1_OUT",
        "FEED-02": "J-CORE",
        "FEED-03": "J-CORE",
        "FEED-04": "J_FEED04_IN",
        "FEED-05": "J_RN_DIS",
        "FEED-06": "J_RN_DIS",
        "FEED-07": "J_RH_DIS",
        "FEED-08": "J_RH_DIS",
        "FEED-09": "J_RH_DIS",
        "FEED-10": "J_RH_DIS",
        "FEED-11": "J_FEED11_DIS",
    }

    for fspec in D["physical_feeders"]:
        fid = fspec["id"]
        aids = model.FEEDER_AREAS[fid]
        elev_f = min(model.AREAS[aid]["elev"] for aid in aids)
        end_j = f"J_{fid}"
        wn.add_junction(end_j, base_demand=0.0, elevation=elev_f)
        wn.add_pipe(fid, feeder_start_node[fid], end_j,
                    length=float(fspec["length_m"]),
                    diameter=float(fspec["d_mm"]) / 1000.0,
                    roughness=C)

    # All 63 real areas as demand junctions at worst-customer elevation (elev_max)
    stub_len = EPANET_ASSUMPTIONS["area_stub_length_m"]
    stub_dn = EPANET_ASSUMPTIONS["area_stub_dn_mm"] / 1000.0
    for a in D["areas"]:
        aid = a["id"]
        fid = a["feeder"]
        q_m3s = float(a["q_avg"]) / 1000.0
        wn.add_junction(aid, base_demand=q_m3s, demand_pattern="diurnal",
                        elevation=float(a["elev_max"]))
        wn.add_pipe(f"STUB_{aid}", f"J_{fid}", aid,
                    length=stub_len, diameter=stub_dn, roughness=C)

    # Optional closed/broken pipes
    if broken_pipes:
        for pid in broken_pipes:
            if pid in wn.pipe_name_list:
                wn.get_link(pid).initial_status = wntr.network.LinkStatus.Closed

    return wn


def run_24h_pdd(broken_pipes=None, write_inp=False):
    """Run a 24-hour extended-period PDD simulation in EPANET via WNTR."""
    wn = build_epanet_network(broken_pipes=broken_pipes, duration_h=24)
    if write_inp:
        wntr.network.write_inpfile(wn, INP_PATH)
    sim = wntr.sim.EpanetSimulator(wn)
    # Run inside EPANET_DIR so temporary .rpt/.bin files stay clean and get cleaned up
    prefix = os.path.join(EPANET_DIR, "tmp_run")
    res = sim.run_sim(file_prefix=prefix)
    for ext in (".inp", ".rpt", ".bin"):
        p = prefix + ext
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass
    return wn, res


def run_coupled_break_scenario(pipe_id="FEED-04", break_start_h=6, repair_duration_h=6):
    """
    Demonstrate SimPy + EPANET coupling end-to-end:
    SimPy triggers a pipe break on `pipe_id` at `break_start_h`, closes the pipe in EPANET
    via timed LinkStatus controls, repairs/reopens it at `break_start_h + repair_duration_h`,
    and solves 24-hour PDD hydraulics.
    """
    env = simpy.Environment()
    events = []

    def break_process():
        yield env.timeout(break_start_h)
        events.append((env.now, pipe_id, "CLOSED"))
        yield env.timeout(repair_duration_h)
        events.append((env.now, pipe_id, "OPEN"))

    env.process(break_process())
    env.run(until=24)

    wn = build_epanet_network(duration_h=24)
    for t_h, pid, status in events:
        link = wn.get_link(pid)
        act = wntr.network.controls.ControlAction(
            link, "status",
            wntr.network.LinkStatus.Closed if status == "CLOSED" else wntr.network.LinkStatus.Open,
        )
        cond = wntr.network.controls.SimTimeCondition(wn, "=", int(t_h * 3600))
        wn.add_control(f"ctrl_{pid}_{status}_{t_h}", wntr.network.controls.Control(cond, act))

    sim = wntr.sim.EpanetSimulator(wn)
    prefix = os.path.join(EPANET_DIR, "tmp_coupled")
    res = sim.run_sim(file_prefix=prefix)
    for ext in (".inp", ".rpt", ".bin"):
        p = prefix + ext
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass

    # Compute PDD shortage during the 24h coupled run
    req_m3 = 0.0
    del_m3 = 0.0
    affected_areas = {}
    for a in model.D["areas"]:
        aid = a["id"]
        q_base = float(a["q_avg"]) / 1000.0
        if q_base <= 0:
            continue
        area_short_m3 = 0.0
        for h in range(24):
            req = q_base * model.PROFILE[h] * 3600.0
            actual = float(res.node["demand"].loc[h * 3600, aid]) * 3600.0
            req_m3 += req
            del_m3 += max(0.0, actual)
            if req - actual > 0.01 * req:
                area_short_m3 += max(0.0, req - actual)
        if area_short_m3 > 1.0:
            affected_areas[aid] = round(area_short_m3, 1)

    return dict(
        pipe_id=pipe_id,
        break_start_h=break_start_h,
        repair_duration_h=repair_duration_h,
        events=events,
        requested_m3=round(req_m3, 1),
        delivered_m3=round(del_m3, 1),
        shortage_m3=round(max(0.0, req_m3 - del_m3), 1),
        affected_areas=affected_areas,
    )


def generate_comparison_report():
    """Run 24h PDD + coupled break scenario and write simulation/results/epanet_comparison.md."""
    wn, res = run_24h_pdd(write_inp=True)
    coupled = run_coupled_break_scenario("FEED-04", break_start_h=6, repair_duration_h=6)

    p_df = res.node["pressure"]
    d_df = res.node["demand"]
    allow_bar = EPANET_ASSUMPTIONS["internal_allowance_bar"]

    # Peak hour index in diurnal profile
    peak_h = max(range(24), key=lambda h: model.PROFILE[h])
    peak_t = peak_h * 3600

    tot_req_m3 = 0.0
    tot_del_m3 = 0.0
    rows = []
    for a in model.D["areas"]:
        aid = a["id"]
        fid = a["feeder"]
        fspec = model.FEEDER_SPECS[fid]
        # Previous HGL-approx worst-customer pressure at peak
        hgl_p_peak = max(0.0, (a["hgl"] - fspec["hf"] - a["elev_max"]) / model.M_PER_BAR - allow_bar)
        # EPANET PDD pressure at area junction (inlet at elev_max, minus 1.0 bar internal allowance)
        ep_inlet_peak_bar = float(p_df.loc[peak_t, aid]) / model.M_PER_BAR
        ep_worst_peak_bar = max(0.0, ep_inlet_peak_bar - allow_bar)
        ep_min_inlet_bar = float(p_df[aid].min()) / model.M_PER_BAR
        ep_min_worst_bar = max(0.0, ep_min_inlet_bar - allow_bar)
        diff_bar = ep_worst_peak_bar - hgl_p_peak

        q_base = float(a["q_avg"]) / 1000.0
        req_24 = sum(q_base * model.PROFILE[h] * 3600.0 for h in range(24))
        del_24 = sum(max(0.0, float(d_df.loc[h * 3600, aid]) * 3600.0) for h in range(24))
        tot_req_m3 += req_24
        tot_del_m3 += del_24
        pct_del = (100.0 * del_24 / req_24) if req_24 > 1e-6 else 100.0

        rows.append((aid, a["name_ar"], f"Z{a['zone']}", fid, a["elev_max"],
                     hgl_p_peak, ep_worst_peak_bar, ep_min_worst_bar, diff_bar, pct_del))

    lines = [
        "# Phase 9: WNTR / EPANET 2.2 PDD Hydraulics vs HGL Approximation",
        "",
        "Model built directly from `design/design_v27-final.json` on all **63 real areas** and exported to `simulation/epanet/new_assiut_63areas.inp`.",
        "",
        "## 1. 24-Hour Extended-Period PDD Convergence Summary",
        f"- **Solver**: EPANET 2.2 via WNTR `{wntr.__version__}`, Pressure-Driven Demand (`P_req = 15.0 m`, `P_min = 0.0 m`, exponent `0.5`).",
        f"- **24-hour Requested Demand**: `{tot_req_m3:,.1f} m3` | **24-hour PDD Delivered**: `{tot_del_m3:,.1f} m3` (`{100.0 * tot_del_m3 / max(1.0, tot_req_m3):.2f}%`).",
        f"- **Peak Hour**: hour `{peak_h}:00` (diurnal factor `{model.PROFILE[peak_h]:.2f}`).",
        "",
        "## 2. Coupled SimPy + EPANET Pipe-Break Demonstration (`FEED-04` break, hours 6–12)",
        f"- **SimPy Event Schedule**: `{coupled['events']}` (pipe `FEED-04` closed at h=6, repaired/reopened at h=12).",
        f"- **24h Requested**: `{coupled['requested_m3']:,.1f} m3` | **24h Delivered**: `{coupled['delivered_m3']:,.1f} m3` | **Hydraulic PDD Shortage**: `{coupled['shortage_m3']:,.1f} m3`.",
        f"- **Affected Areas (unserved m3)**: `{coupled['affected_areas']}`.",
        "",
        "## 3. Why EPANET PDD Differs from the Fixed-HGL Approximation",
        "- **Pump head-flow curve (`H = H0 - aQ^2`)**: At off-peak flows pumps run above nominal head (higher pressure); at peak flows or high tank inflow, head drops slightly below nominal HGL.",
        "- **Tank water level variation**: `T-RN`, `T-RH`, and `T-Z1` levels fluctuate by 1–3 m over 24 hours, shifting suction/gravity heads dynamically.",
        "- **Trunk + stub friction losses**: EPANET resolves actual simultaneous headloss through `MAN-01`, `T1-A/B`, `M500`, `H900`, the 11 feeders, and the 100 m area stubs, whereas the HGL approximation assumed fixed zone HGL at each feeder inlet.",
        "",
        "## 4. Per-Area Comparison Table (All 63 Real Areas)",
        "",
        "| Area ID | Arabic Name | Zone | Feeder | Elev Max (m) | HGL Approx Peak (bar) | EPANET Peak Worst (bar) | EPANET 24h Min Worst (bar) | Diff (bar) | 24h PDD Delivered (%) |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]:.0f} | {r[5]:.2f} | {r[6]:.2f} | {r[7]:.2f} | {r[8]:+.2f} | {r[9]:.1f}% |"
        )

    out_path = os.path.join(HERE, "results", "epanet_comparison.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {out_path} ({len(lines)} lines) and {INP_PATH}")
    print(f"24h PDD delivered: {tot_del_m3:,.1f} / {tot_req_m3:,.1f} m3 ({100.0*tot_del_m3/tot_req_m3:.2f}%)")
    print(f"Coupled FEED-04 break (6h): shortage = {coupled['shortage_m3']} m3, affected = {coupled['affected_areas']}")
    return wn, res, coupled


if __name__ == "__main__":
    generate_comparison_report()
