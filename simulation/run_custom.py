#!/usr/bin/env python3
"""Run custom parameterized SimPy Monte Carlo + hourly export from JSON input.

Reads JSON parameters on stdin (or --input <file>) and emits JSON result on stdout.
Uses simulation/model.py and simulation/export_series.py without modifying baseline outputs.
"""
import argparse
import datetime as dt
import json
import os
import statistics as st
import sys
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import agents  # noqa: E402
import export_series  # noqa: E402
import model  # noqa: E402


def _stat_summary(vals):
    return {
        "mean": float(st.mean(vals)),
        "sd": float(st.stdev(vals)) if len(vals) > 1 else 0.0,
        "min": float(min(vals)),
        "max": float(max(vals)),
        "median": float(st.median(vals)),
    }


def _summarise_custom(reps):
    out = {}
    for k in ("shortage_hours", "hours_counted", "breaks", "shortage_m3", "plant_out_hours", "break_hours"):
        out[k] = _stat_summary([r[k] for r in reps])

    feeders = {}
    for fid in model.FEEDER_SPECS:
        sh = [r["feeder_short_hours"][fid] for r in reps]
        ph = [r["feeder_pressure_hours"][fid] for r in reps]
        sm3 = [r["feeder_short_m3"][fid] for r in reps]
        ev = [r["feeder_short_events"][fid] for r in reps]
        mp = [r["feeder_min_pressure"][fid] for r in reps]
        feeders[fid] = dict(
            short_hours_mean=float(st.mean(sh)),
            short_hours_sd=float(st.stdev(sh)) if len(sh) > 1 else 0.0,
            short_hours_max=float(max(sh)),
            short_m3_mean=float(st.mean(sm3)),
            pressure_hours_mean=float(st.mean(ph)),
            pressure_hours_sd=float(st.stdev(ph)) if len(ph) > 1 else 0.0,
            pressure_hours_max=float(max(ph)),
            events_mean=float(st.mean(ev)),
            min_pressure_mean=float(st.mean(mp)),
            min_pressure_worst=float(min(mp)),
        )
    out["feeders"] = feeders
    out["dma"] = feeders  # schema alias for web viewer compatibility

    areas = {}
    for aid, a in model.AREAS.items():
        sh = [r["area_short_hours"][aid] for r in reps]
        ph = [r["area_pressure_hours"][aid] for r in reps]
        sm3 = [r["area_short_m3"][aid] for r in reps]
        mp = [r["area_min_pressure"][aid] for r in reps]
        areas[aid] = dict(
            id=aid,
            name_ar=a["name_ar"],
            hayy=a["hayy"],
            feeder=a["feeder"],
            trunk=a["trunk"],
            zone=int(a["zone"]),
            short_hours_mean=float(st.mean(sh)),
            short_m3_mean=float(st.mean(sm3)),
            pressure_hours_mean=float(st.mean(ph)),
            min_pressure_mean=float(st.mean(mp)),
        )
    out["areas"] = areas

    dist_to_feeder = {a["design_district_id"]: a["feeder"] for a in model.AREAS.values() if a.get("design_district_id") is not None}
    districts = {}
    for dist in model.DISTRICTS:
        sid = str(dist["id"])
        sh = [r["district_short_hours"][sid] for r in reps]
        ph = [r["district_pressure_hours"][sid] for r in reps]
        sm3 = [r["district_short_m3"][sid] for r in reps]
        mp = [r["district_min_pressure"][sid] for r in reps]
        districts[sid] = dict(
            id=int(dist["id"]),
            name=dist["name"],
            trunk=dist.get("trunk", "T1"),
            zone=int(dist["zone"]),
            dma=dist_to_feeder.get(dist["id"], "FEED-03"),
            short_hours_mean=float(st.mean(sh)),
            short_m3_mean=float(st.mean(sm3)),
            pressure_hours_mean=float(st.mean(ph)),
            min_pressure_mean=float(st.mean(mp)),
        )
    out["districts"] = districts

    tanks = {}
    for k, spec in model.TANKS.items():
        mins = [r["tank_min"][k] for r in reps]
        bd = [r["tank_hours_below_dead"][k] for r in reps]
        tanks[k] = dict(
            cap=float(spec["cap"]),
            dead=float(spec["dead"]),
            min_mean=float(st.mean(mins)),
            min_worst=float(min(mins)),
            hours_at_dead_mean=float(st.mean(bd)),
            pct_empty_years=100.0 * sum(1 for x in bd if x > 0) / len(reps),
        )
    out["tanks"] = tanks

    hrs = sum(r["hours_counted"] for r in reps)
    av = {}
    for g in model.PUMP_GROUPS:
        av[g] = 1.0 - sum(r["group_unavail_hours"][g] for r in reps) / max(1, hrs)
    for seg in model.ALL_SEGS:
        av[seg["id"]] = 1.0 - sum(r["main_unavail_hours"][seg["id"]] for r in reps) / max(1, hrs)
    out["availability_sim"] = av
    out["hours_total"] = hrs
    out["n_reps"] = len(reps)
    out["hours_per_rep"] = reps[0]["hours_counted"]
    out["warmup_h"] = reps[0]["run_metadata"]["warmup"]
    return out


def run_custom_simulation(raw_params):
    t0 = time.time()

    if str(raw_params.get("preset", "")).lower() == "break_13dec":
        import break_13dec  # noqa: E402
        start_hour = int(raw_params.get("start_hour", 9)) % 24
        demand_mult = max(0.5, min(2.5, float(raw_params.get("demand_multiplier", 1.0))))
        n_crews = max(1, min(10, int(raw_params.get("n_repair_crews", model.ASSUMPTIONS["n_repair_crews"]))))
        enable_agents = bool(raw_params.get("enable_agents", False))
        n_tankers = max(0, min(20, int(raw_params.get("n_tankers", 4))))
        seed = max(1, min(99999, int(raw_params.get("seed", 1))))
        break_duration_h = max(1, min(18, int(raw_params.get("break_duration_h", 5))))
        recovery_hours = max(6, 24 - break_duration_h)
        rep13 = break_13dec.run_13dec_replay(
            start_hour=start_hour,
            break_duration_h=break_duration_h,
            recovery_hours=recovery_hours,
            demand_multiplier=demand_mult,
            n_repair_crews=n_crews,
            enable_agents=enable_agents,
            n_tankers=n_tankers,
            seed=seed,
            include_web_timeseries=True,
        )
        s = rep13["summary"]
        now_iso = rep13["generated_at"]
        run_id = f"13dec-{uuid.uuid4().hex[:6]}"

        # Aggregate real EPANET PDD per-feeder metrics so the map shortage overlay & KPIs
        # highlight all affected feeders/areas (including الحي الثالث: شمال الجامعة FEED-06 & ابني بيتك 2 FEED-11)
        aff_by_id = {a["id"]: a for a in rep13["affected_areas"]}
        feeders_mc = {}
        for fid, aids in model.FEEDER_AREAS.items():
            f_aff = [aff_by_id[aid] for aid in aids if aid in aff_by_id]
            sh_max = max((a["shortage_hours"] for a in f_aff), default=0)
            sm3_tot = sum(a["unmet_m3"] for a in f_aff)
            p_min = min((a["min_pressure_bar"] for a in f_aff), default=2.5)
            p_low_h = max(
                (sum(1 for p in a["pressure_break_bar"] if p < 1.5) for a in f_aff),
                default=0,
            )
            feeders_mc[fid] = dict(
                short_hours_mean=float(sh_max),
                short_hours_sd=0.0,
                short_hours_max=float(sh_max),
                short_m3_mean=round(float(sm3_tot), 2),
                pressure_hours_mean=float(p_low_h),
                pressure_hours_sd=0.0,
                pressure_hours_max=float(p_low_h),
                events_mean=1.0 if sh_max > 0 else 0.0,
                min_pressure_mean=round(float(p_min), 2),
                min_pressure_worst=round(float(p_min), 2),
            )
        # Provide both FEED-* and legacy DMA-* keys so mapSceneBuilder highlights every affected area
        dma_mc = dict(feeders_mc)
        for fid, val in feeders_mc.items():
            dma_mc[fid.replace("FEED-", "DMA-")] = val

        return {
            "run_id": run_id,
            "status": "completed",
            "generated_at": now_iso,
            "elapsed_s": round(time.time() - t0, 3),
            "model_version": "epanet-pdd-13dec-replay",
            "design_version": str(model.P.get("version", "v27")),
            "inputs": {
                "preset": "break_13dec",
                "start_hour": start_hour,
                "demand_multiplier": demand_mult,
                "population": int(round(model.P["pop"] * demand_mult)),
                "pop_scale": round(demand_mult, 4),
                "break_scale": 1.0,
                "n_repair_crews": n_crews,
                "break_repair_mean_h": float(break_duration_h),
                "n_reps": 1,
                "seed": seed,
                "hours": 24,
                "warmup": 0,
                "lost_pump_group": None,
                "feed01_on_rh": False,
                "power_outage": False,
                "disable": ["random_breaks"],
                "dispatch_policy": "fcfs",
                "control_policy": "hysteresis",
                "enable_agents": enable_agents,
                "n_tankers": n_tankers if enable_agents else 0,
            },
            "monte_carlo": {
                "shortage_hours": _stat_summary([float(break_duration_h)]),
                "hours_counted": _stat_summary([24.0]),
                "breaks": _stat_summary([1.0]),
                "shortage_m3": _stat_summary([float(s["net_unmet_after_agents_m3"])]),
                "plant_out_hours": _stat_summary([0.0]),
                "break_hours": _stat_summary([float(break_duration_h)]),
                "feeders": feeders_mc,
                "dma": dma_mc,
                "areas": aff_by_id,
                "districts": {},
                "tanks": {
                    tid: {
                        "cap": float(tr["cap_m3"]),
                        "dead": float(model.TANKS[tid]["dead"]),
                        "min_mean": float(tr["min_break_m3"]),
                        "min_worst": float(tr["min_break_m3"]),
                        "hours_at_dead_mean": 0.0,
                        "pct_empty_years": 0.0,
                    }
                    for tid, tr in rep13["timeline"]["tanks"].items()
                },
                "availability_sim": {},
                "hours_total": 24,
                "n_reps": 1,
                "hours_per_rep": 24,
                "warmup_h": 0,
            },
            "timeseries": rep13["web_timeseries"],
            "break_13dec": rep13,
        }

    base_pop = float(model.P["pop"])
    population = max(10000.0, min(500000.0, float(raw_params.get("population", base_pop))))
    pop_scale = population / base_pop
    break_scale = max(0.0, min(20.0, float(raw_params.get("break_scale", 1.0))))
    n_repair_crews = max(1, min(10, int(raw_params.get("n_repair_crews", 2))))
    break_repair_mean_h = max(0.5, min(48.0, float(raw_params.get("break_repair_mean_h", 6.0))))
    n_reps = max(1, min(30, int(raw_params.get("n_reps", 5))))
    seed_start = max(1, min(10000, int(raw_params.get("seed", 1))))
    hours = max(24, min(8760, int(raw_params.get("hours", 8760))))
    warmup = max(0, min(720, int(raw_params.get("warmup", 720))))
    lost_pump_group = raw_params.get("lost_pump_group") or None
    if lost_pump_group not in model.PUMP_GROUPS:
        lost_pump_group = None
    feed01_on_rh = bool(raw_params.get("feed01_on_rh", raw_params.get("dma01_on_rh", False)))
    power_outage = bool(raw_params.get("power_outage", False))
    plant_outage_hours = (4.0, 16.0) if power_outage else None
    disable = [d for d in (raw_params.get("disable") or []) if d in ("plant", "breaks", "pumps")]
    dispatch_policy = str(raw_params.get("dispatch_policy", "fcfs"))
    if dispatch_policy not in ("fcfs", "priority", "nearest", "severity"):
        dispatch_policy = "fcfs"
    control_policy = str(raw_params.get("control_policy", "hysteresis"))
    if control_policy not in ("legacy", "hysteresis", "demand_aware"):
        control_policy = "hysteresis"
    enable_agents = bool(raw_params.get("enable_agents", False))
    n_tankers = max(0, min(12, int(raw_params.get("n_tankers", 4))))

    saved_assumptions = dict(model.ASSUMPTIONS)
    try:
        model.ASSUMPTIONS["n_repair_crews"] = n_repair_crews
        model.ASSUMPTIONS["break_repair_mean_h"] = break_repair_mean_h

        kw = dict(
            hours=hours,
            warmup=warmup,
            break_scale=break_scale,
            pop_scale=pop_scale,
            lost_pump_group=lost_pump_group,
            feed01_on_rh=feed01_on_rh,
            disable=tuple(disable),
            plant_outage_hours=plant_outage_hours,
            dispatch_policy=dispatch_policy,
            control_policy=control_policy,
        )

        reps = [
            model.run_rep(
                seed_start + i,
                agent_layer=(agents.AgentLayer(params={"n_tankers": n_tankers}) if enable_agents else None),
                **kw,
            )
            for i in range(n_reps)
        ]
        mc = _summarise_custom(reps)

        # Also export hourly series & events from seed_start (Rep #1 of this run) for replay
        inst = export_series.InstrumentedReplication(
            seed=seed_start,
            agent_layer=(agents.AgentLayer(params={"n_tankers": n_tankers}) if enable_agents else None),
            **kw,
        )
        inst.run()
        inst.events.sort(key=lambda e: e["t"])

        now_iso = dt.datetime.now(dt.timezone.utc).isoformat()
        run_id = f"run-{uuid.uuid4().hex[:8]}"

        return {
            "run_id": run_id,
            "status": "completed",
            "generated_at": now_iso,
            "elapsed_s": round(time.time() - t0, 3),
            "model_version": model.MODEL_VERSION,
            "design_version": str(model.P.get("version", "v27")),
            "inputs": {
                "population": population,
                "pop_scale": round(pop_scale, 4),
                "break_scale": break_scale,
                "n_repair_crews": n_repair_crews,
                "break_repair_mean_h": break_repair_mean_h,
                "n_reps": n_reps,
                "seed": seed_start,
                "hours": hours,
                "warmup": warmup,
                "lost_pump_group": lost_pump_group,
                "feed01_on_rh": feed01_on_rh,
                "power_outage": power_outage,
                "disable": disable,
                "dispatch_policy": dispatch_policy,
                "control_policy": control_policy,
                "enable_agents": enable_agents,
                "n_tankers": n_tankers if enable_agents else 0,
            },
            "monte_carlo": mc,
            "timeseries": {
                "meta": {
                    "design_version": str(model.P.get("version", "v27")),
                    "generated_at": now_iso,
                    "seed": seed_start,
                    "hours": hours,
                    "rep": 0,
                },
                "hourly": {
                    "t": inst.hourly_t,
                    "demand_ls": inst.hourly_demand_ls,
                    "tanks": inst.hourly_tanks,
                    "short_dmas": inst.hourly_short_dmas,
                },
                "events": inst.events,
            },
        }
    finally:
        model.ASSUMPTIONS.clear()
        model.ASSUMPTIONS.update(saved_assumptions)


def main():
    parser = argparse.ArgumentParser(description="Execute parameterized SimPy simulation run.")
    parser.add_argument("--input", help="Optional JSON input file; defaults to stdin")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            raw = f.read()
    else:
        raw = sys.stdin.read()

    params = json.loads(raw) if raw.strip() else {}
    result = run_custom_simulation(params)
    sys.stdout.write(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
