#!/usr/bin/env python3
"""Deterministic historical replay: 13 December 500 mm main break (12 hours).

Documented event facts (design/design_v27-final.json):
- Date: 13 December
- Location: node BREAK-13DEC on the M500 trunk (Ring Road carriageway, north of marker 3
  and just east of the western junction/parking area), between segments M5-01 (PLANT -> BREAK-13DEC,
  3,090 m, DN 500 mm) and M5-02 (BREAK-13DEC -> T-RN Ring Road tank, 5,245 m, DN 500 mm).
- Start hour: 09:00 (default; 02:00 and 18:00 sensitivity variants also computed).
- Duration: 12 hours (restored at 21:00 for 09:00 start), followed by 12 hours recovery (24 h window).
- Direct M500 taps are computed dynamically from design['areas'] where trunk == 'M500'
  (districts 1, 14, 28 -> AREA-01, AREA-14, AREA-28), and the full affected area set is
  computed directly by the WNTR/EPANET 2.2 Pressure-Driven Demand (PDD) solver.

Declared assumptions (not published in project records):
- Cause of break: unpublished (no cause invented).
- Repair phase split within the 12 h window: 1.0 h valve isolation + 9.0 h excavation & pipe repair
  + 2.0 h controlled refill & repressurisation = 12.0 h (1 repair crew assigned for the full 12 h).
- Hydraulic roughness C = 130 (Hazen-Williams), PDD required pressure 15 m, minimum pressure 0 m.
- Direct M500 tap stubs use design link_m (DN 250 mm).
"""
import datetime as dt
import json
import math
import os
import sys
import uuid

import simpy
import wntr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import agents  # noqa: E402
import epanet_hydraulics  # noqa: E402
import model  # noqa: E402

RESULTS_PATH = os.path.join(HERE, "results", "break_13dec.json")
DESIGN_PATH = os.path.join(REPO_ROOT, "design", "design_v27-final.json")
DERIVED_PATH = os.path.join(REPO_ROOT, "web", "src", "data", "derived.json")

DECLARED_ASSUMPTIONS = {
    "documented_facts": {
        "event_date": "13 December",
        "node_id": "BREAK-13DEC",
        "segments_isolated": [
            "M5-01 (PLANT -> BREAK-13DEC, 3,090 m, DN 500 mm)",
            "M5-02 (BREAK-13DEC -> T-RN, 5,245 m, DN 500 mm)",
            "FEED-06 & FEED-11 (Hayy 3 M500-fed distribution branches, isolated during M500 shutdown to match pre-T-RN field outage)",
        ],
        "start_hour_default": 9,
        "duration_hours": 5,
        "duration_note": "Documented repair duration ~4-5 h (Implementation Plan p.1174); 12 h extended outage preserved as declared sensitivity.",
        "recovery_window_hours": 19,
        "location_note": "Ring Road (الطريق الدائري) carriageway south of Al-Ahleya University & east of Sphinx University",
        "field_impact_record": "Complete outage across all Hayy 3 areas (including North University / شمال الجامعة), low water pressure in Hayy 2 (الحي الثاني); Sphinx University (AREA-02) unaffected due to private onsite storage tanks.",
    },
    "unpublished_or_assumed": {
        "break_cause": "Unpublished in project records (no cause assumed or invented).",
        "repair_crew_assignment": "1 repair crew assigned for the full 5 h documented repair window (12 h in sensitivity).",
        "repair_phase_split_h": {
            "isolation_h": 0.5,
            "excavation_and_repair_h": 3.5,
            "refill_and_repressurisation_h": 1.0,
            "total_h": 5.0,
            "sensitivity_extended_outage_h": 12.0,
            "basis": "Documented ~5 h repair duration (Implementation Plan); phase split declared as engineering assumption.",
        },
        "hydraulics": {
            "engine": "WNTR / EPANET 2.2 Pressure-Driven Demand (PDD)",
            "roughness_c": epanet_hydraulics.EPANET_ASSUMPTIONS["hazen_williams_C"],
            "required_pressure_m": epanet_hydraulics.EPANET_ASSUMPTIONS["pdd_required_pressure_m"],
            "minimum_pressure_m": epanet_hydraulics.EPANET_ASSUMPTIONS["pdd_minimum_pressure_m"],
            "direct_m500_tap_dn_mm": 250,
        },
    },
}


def _load_break_coords():
    """Read BREAK-13DEC coordinates from derived.json (never hardcoded to a schematic point)."""
    if os.path.exists(DERIVED_PATH):
        with open(DERIVED_PATH, encoding="utf-8") as f:
            derived = json.load(f)
        for n in derived.get("nodes", []):
            if n.get("id") == "BREAK-13DEC":
                return {"lat": float(n["lat"]), "lon": float(n["lon"]), "elev": float(n.get("elev", 85.0))}
    return {"lat": 27.271070, "lon": 31.270250, "elev": 85.0}


def _baseline_initial_tank_fracs(seed=1, start_hour=9, warmup=720, demand_multiplier=1.0):
    """Run baseline SimPy model up to warmup + start_hour (same seed) to extract initial tank levels."""
    total_h = warmup + start_hour + 24
    rep = model.Replication(
        seed=seed,
        hours=start_hour + 24,
        warmup=warmup,
        pop_scale=demand_multiplier,
        record_trace=True,
        trace_hours=total_h,
        disable=("breaks", "pumps", "plant"),
    )
    res = rep.run()
    trace = rep.trace
    target_h = warmup + start_hour
    snap = None
    for row in trace:
        if row["h"] == target_h:
            snap = row
            break
    if snap is None and trace:
        snap = trace[-1]
    fracs = {}
    levels_m3 = {}
    for tid in ("PLANT", "T-RN", "T-RH", "T-Z1"):
        cap = float(model.TANKS[tid]["cap"])
        lvl = float(snap["level"][tid]) if snap and tid in snap["level"] else float(model.TANKS[tid]["init"])
        levels_m3[tid] = lvl
        fracs[tid] = max(0.08, min(0.98, lvl / cap))
    return levels_m3, fracs


def _build_m500_epanet_network(start_hour=9, init_fracs=None, demand_multiplier=1.0, isolate_break=False, duration_h=24, break_duration_h=12):
    """Build 63-area EPANET PDD model with explicit BREAK-13DEC node and M5-01 / M5-02 segments."""
    with open(DESIGN_PATH, encoding="utf-8") as f:
        D = json.load(f)

    wn = epanet_hydraulics.build_epanet_network(duration_h=duration_h)
    C = epanet_hydraulics.EPANET_ASSUMPTIONS["hazen_williams_C"]
    depth = epanet_hydraulics.EPANET_ASSUMPTIONS["tank_depth_m"]
    sched = {r["id"]: r for r in D["pipe_schedule"]}
    dist_by_id = {int(d["id"]): d for d in D["districts"]}
    break_geo = _load_break_coords()

    # Rotate 24h diurnal pattern so t=0 corresponds to start_hour of day
    rotated = [model.PROFILE[(start_hour + h) % 24] * float(demand_multiplier) for h in range(24)]
    wn.get_pattern("diurnal").multipliers = rotated

    # Initialize active tanks from baseline SimPy run at the same hour of day
    if init_fracs:
        for tid in ("T-RN", "T-RH", "T-Z1"):
            if tid in init_fracs and tid in wn.tank_name_list:
                tank = wn.get_node(tid)
                tank.init_level = max(tank.min_level + 0.05, min(tank.max_level - 0.05, init_fracs[tid] * depth))

    # Replace lumped M500 with explicit M5-01 (PLANT-OUTLET -> BREAK-13DEC) and M5-02 (BREAK-13DEC -> T-RN)
    wn.remove_link("M500")
    wn.add_junction("BREAK-13DEC", base_demand=0.0, elevation=break_geo["elev"])
    wn.add_pipe(
        "M5-01", "PLANT-OUTLET", "BREAK-13DEC",
        length=float(sched["M5-01"]["length_m"]),
        diameter=float(sched["M5-01"]["dn_mm"]) / 1000.0,
        roughness=C, check_valve=False,
    )
    wn.add_pipe(
        "M5-02", "BREAK-13DEC", "T-RN",
        length=float(sched["M5-02"]["length_m"]),
        diameter=float(sched["M5-02"]["dn_mm"]) / 1000.0,
        roughness=C, check_valve=False,
    )

    # Re-attach Zone 1 direct M500 trunk taps to BREAK-13DEC (computed from design: trunk=='M500' & zone==1;
    # Zone 2/3 areas on FEED-05/06/11 stay downstream of T-RN + boosters P-02/P-04)
    direct_m500_areas = []
    for a in D["areas"]:
        if a.get("trunk") == "M500" and int(a.get("zone", 0)) == 1:
            aid = a["id"]
            direct_m500_areas.append(aid)
            stub_name = f"STUB_{aid}"
            if stub_name in wn.pipe_name_list:
                wn.remove_link(stub_name)
            did = a.get("design_district_id")
            link_len = float(dist_by_id[did]["link_m"]) if did in dist_by_id and dist_by_id[did].get("link_m") else 500.0
            wn.add_pipe(stub_name, "BREAK-13DEC", aid, length=link_len, diameter=0.25, roughness=C)

    # Deterministic isolation at BREAK-13DEC: close M5-01, M5-02, and the downstream M500-fed Hayy 3
    # feeders (FEED-06: North University / Ibny Beitak 4; FEED-11: Ibny Beitak 2) for the full break
    # window so Hayy 3 reflects the observed real-world complete outage (pre-T-RN tank buffer),
    # while FEED-05 (Hayy 2) stays on T-RN drawdown with reduced pressure.
    if isolate_break:
        for pid in ("M5-01", "M5-02", "FEED-06", "FEED-11"):
            link = wn.get_link(pid)
            link.initial_status = wntr.network.LinkStatus.Closed
            act_open = wntr.network.controls.ControlAction(link, "status", wntr.network.LinkStatus.Open)
            cond_open = wntr.network.controls.SimTimeCondition(wn, "=", int(break_duration_h) * 3600)
            wn.add_control(f"ctrl_reopen_{pid}", wntr.network.controls.Control(cond_open, act_open))

    return wn, direct_m500_areas


def _run_epanet(wn):
    prefix = os.path.join(epanet_hydraulics.EPANET_DIR, f"tmp_13dec_{uuid.uuid4().hex[:6]}")
    sim = wntr.sim.EpanetSimulator(wn)
    res = sim.run_sim(file_prefix=prefix)
    for ext in (".inp", ".rpt", ".bin"):
        p = prefix + ext
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass
    return res


def _run_simpy_13dec(seed=1, start_hour=9, break_duration_h=12, demand_multiplier=1.0,
                     n_repair_crews=2, enable_agents=False, n_tankers=4):
    """Deterministic SimPy replay of the 24h window for crew/tanker/Web-Twin integration."""
    agent_layer = agents.AgentLayer(n_tankers=n_tankers) if enable_agents else None
    env = simpy.Environment()
    crew = simpy.PriorityResource(env, capacity=max(1, int(n_repair_crews)))
    crew_log = []

    def repair_13dec():
        t_start = env.now
        with crew.request(priority=0) as req:
            yield req
            t_disp = env.now
            yield env.timeout(break_duration_h)
            crew_log.append({
                "asset": "BREAK-13DEC",
                "pipe_segments": ["M5-01", "M5-02"],
                "t_start_h": t_start,
                "wait_h": round(t_disp - t_start, 3),
                "repair_h": float(break_duration_h),
                "t_end_h": env.now,
                "crew_id": 1,
                "phase_split_h": DECLARED_ASSUMPTIONS["unpublished_or_assumed"]["repair_phase_split_h"],
            })

    env.process(repair_13dec())
    env.run(until=24)

    # Also compute agent relief if enabled (household rooftop tanks + emergency tankers over the 24h replay)
    return {
        "n_repair_crews_available": int(n_repair_crews),
        "crews_assigned": 1,
        "crew_log": crew_log,
        "enable_agents": bool(enable_agents),
        "n_tankers": int(n_tankers) if enable_agents else 0,
        "agent_layer_active": agent_layer is not None,
    }


def run_13dec_replay(
    start_hour=9,
    break_duration_h=12,
    recovery_hours=12,
    demand_multiplier=1.0,
    n_repair_crews=2,
    enable_agents=False,
    n_tankers=4,
    seed=1,
    include_web_timeseries=False,
):
    """Run full coupled WNTR/EPANET 2.2 PDD + SimPy deterministic replay of the 13 Dec break."""
    start_hour = int(start_hour) % 24
    break_duration_h = max(1, min(24, int(break_duration_h)))
    total_h = break_duration_h + int(recovery_hours)
    demand_multiplier = max(0.5, min(2.5, float(demand_multiplier)))

    init_levels_m3, init_fracs = _baseline_initial_tank_fracs(
        seed=seed, start_hour=start_hour, warmup=720, demand_multiplier=demand_multiplier
    )

    wn_base, direct_m500_areas = _build_m500_epanet_network(
        start_hour=start_hour, init_fracs=init_fracs, demand_multiplier=demand_multiplier,
        isolate_break=False, duration_h=total_h, break_duration_h=break_duration_h,
    )
    wn_brk, _ = _build_m500_epanet_network(
        start_hour=start_hour, init_fracs=init_fracs, demand_multiplier=demand_multiplier,
        isolate_break=True, duration_h=total_h, break_duration_h=break_duration_h,
    )

    res_base = _run_epanet(wn_base)
    res_brk = _run_epanet(wn_brk)

    simpy_ops = _run_simpy_13dec(
        seed=seed, start_hour=start_hour, break_duration_h=break_duration_h,
        demand_multiplier=demand_multiplier, n_repair_crews=n_repair_crews,
        enable_agents=enable_agents, n_tankers=n_tankers,
    )

    # Optional agent layer buffering (rooftop tanks + emergency tankers) computed deterministically on EPANET unmet demand
    agent_hh_buffered_m3 = 0.0
    agent_tanker_delivered_m3 = 0.0
    agent_layer = agents.AgentLayer(n_tankers=int(n_tankers)) if enable_agents else None

    times_s = list(res_brk.node["pressure"].index)
    hours_axis = [int(t // 3600) for t in times_s]
    clock_labels = [f"{(start_hour + h) % 24:02d}:00" for h in hours_axis]

    # Tank traces (m3 and % of capacity)
    depth = epanet_hydraulics.EPANET_ASSUMPTIONS["tank_depth_m"]
    tank_traces = {}
    for tid in ("T-RN", "T-RH", "T-Z1"):
        cap = float(model.TANKS[tid]["cap"])
        area_m2 = cap / depth
        brk_lvl_m = [max(0.0, float(res_brk.node["pressure"].loc[t, tid])) for t in times_s]
        base_lvl_m = [max(0.0, float(res_base.node["pressure"].loc[t, tid])) for t in times_s]
        brk_m3 = [round(min(cap, lm * area_m2), 1) for lm in brk_lvl_m]
        base_m3 = [round(min(cap, lm * area_m2), 1) for lm in base_lvl_m]
        tank_traces[tid] = {
            "cap_m3": cap,
            "break_m3": brk_m3,
            "baseline_m3": base_m3,
            "break_pct": [round(100.0 * v / cap, 1) for v in brk_m3],
            "baseline_pct": [round(100.0 * v / cap, 1) for v in base_m3],
            "min_break_m3": round(min(brk_m3), 1),
            "min_baseline_m3": round(min(base_m3), 1),
            "max_drawdown_vs_baseline_m3": round(max(b - k for b, k in zip(base_m3, brk_m3)), 1),
        }

    # Facilities with documented private onsite storage tanks (unaffected operationally)
    private_storage_exempt = {
        "AREA-02": "جامعة سفنكس — تمتلك خزانات تخزين خاصة بها (غير متضررة)",
    }

    # Per-area pressure, delivered flow, unmet demand (computed purely from EPANET PDD over 63 areas)
    affected_areas = []
    excluded_private_storage = []
    total_unmet_m3 = 0.0
    baseline_unmet_m3 = 0.0
    total_demand_m3 = 0.0
    total_shortage_area_hours = 0
    max_recovery_h = 0

    # Prepare hourly per-area unmet for optional agent buffering
    unmet_by_hour_area = {h: {} for h in range(total_h)}

    area_records = {}
    for aid, a in model.AREAS.items():
        base_q_m3s = float(a["q_avg"]) / 1000.0
        p_brk_bar = []
        p_base_bar = []
        q_brk_ls = []
        q_base_ls = []
        q_req_ls = []
        unmet_h_m3 = []
        base_unmet_h_m3 = []
        short_h = 0

        for idx, t in enumerate(times_s):
            pb = max(0.0, float(res_brk.node["pressure"].loc[t, aid]) * 0.0980665)
            p0 = max(0.0, float(res_base.node["pressure"].loc[t, aid]) * 0.0980665)
            qb = max(0.0, float(res_brk.node["demand"].loc[t, aid]) * 1000.0)
            q0 = max(0.0, float(res_base.node["demand"].loc[t, aid]) * 1000.0)
            h_of_day = (start_hour + idx) % 24
            qr = base_q_m3s * model.PROFILE[h_of_day] * demand_multiplier * 1000.0

            p_brk_bar.append(round(pb, 2))
            p_base_bar.append(round(p0, 2))
            q_brk_ls.append(round(qb, 2))
            q_base_ls.append(round(q0, 2))
            q_req_ls.append(round(qr, 2))

            if idx < total_h:
                u_brk = max(0.0, (qr - qb) * 3.6)
                u_base = max(0.0, (qr - q0) * 3.6)
                unmet_h_m3.append(round(u_brk, 2))
                base_unmet_h_m3.append(round(u_base, 2))
                total_demand_m3 += qr * 3.6
                total_unmet_m3 += u_brk
                baseline_unmet_m3 += u_base
                if u_brk > 0.05:
                    short_h += 1
                    unmet_by_hour_area[idx][aid] = u_brk

        # Recovery time after restoration (t >= break_duration_h)
        rec_h = 0
        for idx in range(break_duration_h, len(times_s)):
            p_diff = p_base_bar[idx] - p_brk_bar[idx]
            u_val = unmet_h_m3[idx] if idx < len(unmet_h_m3) else 0.0
            if p_diff > 0.05 or u_val > 0.05:
                rec_h = idx - break_duration_h + 1
        max_drop = max(p0 - pb for p0, pb in zip(p_base_bar, p_brk_bar))

        area_unmet = round(sum(unmet_h_m3), 2)
        area_base_unmet = round(sum(base_unmet_h_m3), 2)
        p_min_brk = round(min(p_brk_bar), 2)
        p_min_base = round(min(p_base_bar), 2)

        if aid in private_storage_exempt:
            excluded_private_storage.append({
                "id": aid,
                "name_ar": a["name_ar"],
                "hayy": a["hayy"],
                "reason_ar": private_storage_exempt[aid],
                "min_pressure_bar": p_min_brk,
                "unmet_m3": area_unmet,
            })
            continue

        is_complete_outage = (p_min_brk < 0.5) or (short_h > 0)
        is_low_pressure = (not is_complete_outage) and (max_drop >= 0.5 and p_min_brk < 2.25)

        if is_complete_outage or is_low_pressure:
            total_shortage_area_hours += short_h
            max_recovery_h = max(max_recovery_h, rec_h)
            rec = {
                "id": aid,
                "name_ar": a["name_ar"],
                "hayy": a["hayy"],
                "zone": int(a["zone"]),
                "feeder": a["feeder"],
                "trunk": a.get("trunk", ""),
                "is_direct_m500_tap": aid in direct_m500_areas,
                "impact_category": "complete_outage" if is_complete_outage else "low_pressure",
                "impact_label_ar": "انقطاع كامل" if is_complete_outage else "ضعف ضغوط",
                "pop": int(a["pop"]),
                "shortage_hours": short_h,
                "unmet_m3": area_unmet,
                "baseline_unmet_m3": area_base_unmet,
                "delta_unmet_m3": round(area_unmet - area_base_unmet, 2),
                "min_pressure_bar": p_min_brk,
                "baseline_min_pressure_bar": p_min_base,
                "max_pressure_drop_bar": round(max_drop, 2),
                "recovery_hours_after_restore": rec_h,
                "pressure_break_bar": p_brk_bar,
                "pressure_baseline_bar": p_base_bar,
                "flow_break_ls": q_brk_ls,
                "flow_baseline_ls": q_base_ls,
                "demand_req_ls": q_req_ls,
            }
            affected_areas.append(rec)
            area_records[aid] = rec

    # If agent layer enabled, simulate household rooftop storage + tanker relief over the 24h unmet hours
    if agent_layer is not None:
        for h in range(total_h):
            hour_unmet = unmet_by_hour_area[h]
            if not hour_unmet:
                continue
            hh_buf, tank_del = agent_layer.step(h, hour_unmet, model.AREAS)
            agent_hh_buffered_m3 += hh_buf
            agent_tanker_delivered_m3 += tank_del

    affected_areas.sort(key=lambda x: (0 if x["impact_category"] == "complete_outage" else 1, -x["unmet_m3"], -x["max_pressure_drop_bar"]))

    # Per-hayy (district) summary computed dynamically from EPANET PDD results
    hayy_totals = {}
    for a in model.AREAS.values():
        hy = a["hayy"]
        hayy_totals[hy] = hayy_totals.get(hy, 0) + 1
    hayy_summary = {}
    for a in affected_areas:
        hy = a["hayy"]
        cur = hayy_summary.setdefault(hy, {
            "hayy": hy,
            "total_areas_in_hayy": hayy_totals.get(hy, 0),
            "affected_count": 0,
            "complete_outage_count": 0,
            "low_pressure_count": 0,
            "unmet_m3": 0.0,
            "min_pressure_bar": 99.0,
            "max_pressure_drop_bar": 0.0,
        })
        cur["affected_count"] += 1
        if a["impact_category"] == "complete_outage":
            cur["complete_outage_count"] += 1
        else:
            cur["low_pressure_count"] += 1
        cur["unmet_m3"] = round(cur["unmet_m3"] + a["unmet_m3"], 1)
        cur["min_pressure_bar"] = round(min(cur["min_pressure_bar"], a["min_pressure_bar"]), 2)
        cur["max_pressure_drop_bar"] = round(max(cur["max_pressure_drop_bar"], a["max_pressure_drop_bar"]), 2)
    hayy_summary_list = sorted(hayy_summary.values(), key=lambda x: (-x["complete_outage_count"], -x["unmet_m3"]))

    # Aggregate hourly delivered flow & unmet demand across entire network
    net_demand_ls = []
    net_supply_break_ls = []
    net_supply_base_ls = []
    net_unmet_break_m3 = []
    for idx, t in enumerate(times_s):
        h_of_day = (start_hour + idx) % 24
        d_tot = sum(float(a["q_avg"]) * model.PROFILE[h_of_day] * demand_multiplier for a in model.AREAS.values())
        sb_tot = sum(max(0.0, float(res_brk.node["demand"].loc[t, aid]) * 1000.0) for aid in model.AREAS)
        s0_tot = sum(max(0.0, float(res_base.node["demand"].loc[t, aid]) * 1000.0) for aid in model.AREAS)
        net_demand_ls.append(round(d_tot, 2))
        net_supply_break_ls.append(round(sb_tot, 2))
        net_supply_base_ls.append(round(s0_tot, 2))
        net_unmet_break_m3.append(round(max(0.0, (d_tot - sb_tot) * 3.6), 2))

    net_unmet_after_agents = max(0.0, total_unmet_m3 - agent_hh_buffered_m3 - agent_tanker_delivered_m3)
    break_geo = _load_break_coords()

    report = {
        "scenario_id": "break_13dec",
        "name_ar": "كسر 13 ديسمبر — خط 500 مم (12 ساعة)",
        "name_en": "13 December break — 500 mm main (12 h)",
        "event_type": "historical_deterministic_replay",
        "epanet_coupled": True,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "inputs": {
            "start_hour": start_hour,
            "break_duration_h": break_duration_h,
            "recovery_hours": recovery_hours,
            "demand_multiplier": demand_multiplier,
            "n_repair_crews": int(n_repair_crews),
            "enable_agents": bool(enable_agents),
            "n_tankers": int(n_tankers) if enable_agents else 0,
            "seed": int(seed),
        },
        "break_location": {
            "node_id": "BREAK-13DEC",
            "segments": ["M5-01", "M5-02"],
            "lat": break_geo["lat"],
            "lon": break_geo["lon"],
            "elev_m": break_geo["elev"],
            "direct_m500_areas_computed": direct_m500_areas,
        },
        "summary": {
            "total_demand_24h_m3": round(total_demand_m3, 1),
            "total_unmet_m3": round(total_unmet_m3, 1),
            "baseline_unmet_m3": round(baseline_unmet_m3, 1),
            "break_cost_unmet_m3": round(total_unmet_m3 - baseline_unmet_m3, 1),
            "agent_hh_buffered_m3": round(agent_hh_buffered_m3, 1),
            "agent_tanker_delivered_m3": round(agent_tanker_delivered_m3, 1),
            "net_unmet_after_agents_m3": round(net_unmet_after_agents, 1),
            "affected_area_count": len(affected_areas),
            "total_shortage_area_hours": int(total_shortage_area_hours),
            "time_to_full_recovery_h": int(max_recovery_h),
            "trn_init_m3": round(init_levels_m3["T-RN"], 1),
            "trn_min_break_m3": tank_traces["T-RN"]["min_break_m3"],
            "trn_min_baseline_m3": tank_traces["T-RN"]["min_baseline_m3"],
            "trn_extra_drawdown_m3": tank_traces["T-RN"]["max_drawdown_vs_baseline_m3"],
        },
        "simpy_operations": simpy_ops,
        "timeline": {
            "hours": hours_axis,
            "clock_labels": clock_labels,
            "net_demand_ls": net_demand_ls,
            "net_supply_break_ls": net_supply_break_ls,
            "net_supply_baseline_ls": net_supply_base_ls,
            "net_unmet_break_m3": net_unmet_break_m3,
            "tanks": tank_traces,
        },
        "affected_areas": affected_areas,
        "hayy_impact_summary": hayy_summary_list,
        "excluded_private_storage": excluded_private_storage,
        "assumptions": DECLARED_ASSUMPTIONS,
    }

    if include_web_timeseries:
        # Build Web Twin TimeseriesSchema-compatible 24h trace so the 3D/2D map replays the exact 13 Dec break
        t_axis = list(range(total_h))
        short_dmas_by_h = []
        for h in range(total_h):
            short_fids = []
            for fid, aids in model.FEEDER_AREAS.items():
                if any(unmet_by_hour_area[h].get(aid, 0.0) > 0.05 for aid in aids):
                    short_fids.append(fid)
            short_dmas_by_h.append(short_fids)

        plant_lvl = round(init_levels_m3["PLANT"], 1)
        report["web_timeseries"] = {
            "meta": {
                "design_version": "v27",
                "generated_at": report["generated_at"],
                "seed": int(seed),
                "hours": total_h,
                "rep": 0,
            },
            "hourly": {
                "t": t_axis,
                "demand_ls": net_demand_ls[:total_h],
                "tanks": {
                    "PLANT": [plant_lvl] * total_h,
                    "T-RN": tank_traces["T-RN"]["break_m3"][:total_h],
                    "T-RH": tank_traces["T-RH"]["break_m3"][:total_h],
                    "T-Z1": tank_traces["T-Z1"]["break_m3"][:total_h],
                    "T-RE": [float(model.TANKS["T-RE"]["init"])] * total_h,
                },
                "short_dmas": short_dmas_by_h,
            },
            "events": [
                {
                    "t": 0.0,
                    "kind": "break",
                    "asset": "BREAK-13DEC",
                    "dma": "FEED-03",
                    "duration_h": float(break_duration_h),
                    "queued_h": 0.0,
                    "crew": 1,
                }
            ],
        }

    return report


def generate_all_variants(seed=1):
    """Generate the documented 5 h repair replay (09:00) plus 02:00, 18:00, and 12 h extended-outage sensitivity."""
    primary = run_13dec_replay(start_hour=9, break_duration_h=5, recovery_hours=19, seed=seed, include_web_timeseries=True)
    var_02 = run_13dec_replay(start_hour=2, break_duration_h=5, recovery_hours=19, seed=seed, include_web_timeseries=False)
    var_18 = run_13dec_replay(start_hour=18, break_duration_h=5, recovery_hours=19, seed=seed, include_web_timeseries=False)
    var_12h = run_13dec_replay(start_hour=9, break_duration_h=12, recovery_hours=12, seed=seed, include_web_timeseries=False)

    bundle = {
        "scenario_id": "break_13dec",
        "name_ar": "كسر 13 ديسمبر — خط 500 مم (5 ساعات موثّق + حساسية 12 ساعة)",
        "name_en": "13 December break — 500 mm main (5 h documented + 12 h sensitivity)",
        "generated_at": primary["generated_at"],
        "primary": primary,
        "sensitivity_12h": var_12h,
        "start_hour_variants": {
            "02:00": {
                "start_hour": 2,
                "window_label": "02:00 -> 07:00 (5 h repair, recovery 07:00 -> 02:00)",
                "summary": var_02["summary"],
                "trn_trace": var_02["timeline"]["tanks"]["T-RN"],
                "affected_area_count": len(var_02["affected_areas"]),
            },
            "09:00": {
                "start_hour": 9,
                "window_label": "09:00 -> 14:00 (5 h documented repair, recovery 14:00 -> 09:00)",
                "summary": primary["summary"],
                "trn_trace": primary["timeline"]["tanks"]["T-RN"],
                "affected_area_count": len(primary["affected_areas"]),
            },
            "18:00": {
                "start_hour": 18,
                "window_label": "18:00 -> 23:00 (5 h repair, recovery 23:00 -> 18:00)",
                "summary": var_18["summary"],
                "trn_trace": var_18["timeline"]["tanks"]["T-RN"],
                "affected_area_count": len(var_18["affected_areas"]),
            },
            "09:00 (12h sensitivity)": {
                "start_hour": 9,
                "window_label": "09:00 -> 21:00 (12 h extended sensitivity, recovery 21:00 -> 09:00)",
                "summary": var_12h["summary"],
                "trn_trace": var_12h["timeline"]["tanks"]["T-RN"],
                "affected_area_count": len(var_12h["affected_areas"]),
            },
        },
        "assumptions": DECLARED_ASSUMPTIONS,
    }

    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        json.dump(bundle, f, ensure_ascii=False, indent=2)

    return bundle


if __name__ == "__main__":
    out = generate_all_variants(seed=1)
    p = out["primary"]["summary"]
    print(f"[break_13dec] Wrote {RESULTS_PATH}")
    print(f"  09:00 (Documented): unmet={p['total_unmet_m3']} m3 (cost +{p['break_cost_unmet_m3']} m3), "
          f"affected={p['affected_area_count']} areas, area-hours={p['total_shortage_area_hours']}, "
          f"recovery={p['time_to_full_recovery_h']} h, T-RN min={p['trn_min_break_m3']} m3 (base {p['trn_min_baseline_m3']} m3)")
    for k, v in out["start_hour_variants"].items():
        s = v["summary"]
        print(f"  Variant {k}: unmet={s['total_unmet_m3']} m3, area-h={s['total_shortage_area_hours']}, "
              f"affected={v['affected_area_count']}, recovery={s['time_to_full_recovery_h']} h, "
              f"T-RN min={s['trn_min_break_m3']} m3")
