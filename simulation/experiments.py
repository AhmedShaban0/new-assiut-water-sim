#!/usr/bin/env python3
"""
Phase 4 & Phase 5 — Reproducible Experiment Suite (Experiments A through J)
+ Monte Carlo 95% Confidence Intervals, Percentiles, & Reliability Analysis.

Every scenario uses deterministic paired seeds (1..n_reps) and outputs
machine-readable JSON (`simulation/results/experiments.json`) consumed directly
by the Web Twin Analytics Dashboard, plus statistical plots in `simulation/figures/`.
"""

from concurrent.futures import ProcessPoolExecutor
import datetime as dt
import json
import math
import os
import statistics as st
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import agents  # noqa: E402
import model  # noqa: E402

RES_DIR = os.path.join(HERE, "results")
FIG_DIR = os.path.join(HERE, "figures")
os.makedirs(RES_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)


def _stats_block(vals):
    n = len(vals)
    arr = np.array(vals, dtype=float)
    mean = float(np.mean(arr))
    sd = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 1 else 0.0
    # t-critical approximation (1.96 for n>=30, 2.045 for n=30, 2.262 for n=10)
    t_crit = 2.045 if n >= 25 else (2.145 if n >= 15 else 2.262)
    ci_half = t_crit * se
    return dict(
        n=n,
        mean=round(mean, 3),
        sd=round(sd, 3),
        se=round(se, 3),
        ci95_low=round(max(0.0, mean - ci_half), 3),
        ci95_high=round(mean + ci_half, 3),
        median=round(float(np.median(arr)), 3),
        min=round(float(np.min(arr)), 3),
        max=round(float(np.max(arr)), 3),
        p5=round(float(np.percentile(arr, 5)), 3),
        p25=round(float(np.percentile(arr, 25)), 3),
        p75=round(float(np.percentile(arr, 75)), 3),
        p95=round(float(np.percentile(arr, 95)), 3),
    )


def _run_one_exp_rep(args):
    seed, n_crews, break_repair_mean_h, enable_agents, n_tankers, model_kw = args
    saved_crews = model.ASSUMPTIONS["n_repair_crews"]
    saved_repair = model.ASSUMPTIONS["break_repair_mean_h"]
    model.ASSUMPTIONS["n_repair_crews"] = n_crews
    model.ASSUMPTIONS["break_repair_mean_h"] = break_repair_mean_h
    try:
        ag = agents.AgentLayer(params={"n_tankers": n_tankers}) if enable_agents else None
        return model.run_rep(seed, agent_layer=ag, **model_kw)
    finally:
        model.ASSUMPTIONS["n_repair_crews"] = saved_crews
        model.ASSUMPTIONS["break_repair_mean_h"] = saved_repair


def run_experiment(exp_id, group, label, description, n_reps=10,
                   n_crews=2, break_repair_mean_h=6.0, enable_agents=False,
                   n_tankers=4, **model_kw):
    """Run n_reps paired replications in parallel and compute full reliability & CI statistics."""
    tasks = [(s, n_crews, break_repair_mean_h, enable_agents, n_tankers, model_kw)
             for s in range(1, n_reps + 1)]
    with ProcessPoolExecutor() as ex:
        reps = list(ex.map(_run_one_exp_rep, tasks))

    short_h = [r["shortage_hours"] for r in reps]
    short_m3 = [r["shortage_m3"] for r in reps]
    dem_m3 = [r["demand_m3"] for r in reps]
    sup_m3 = [r["supply_m3"] for r in reps]
    breaks = [r["breaks_counted"] for r in reps]
    brk_h = [r["break_hours_counted"] for r in reps]
    p_viol = [sum(r["feeder_pressure_hours"].values()) for r in reps]
    rh_cyc = [r["cycles"]["RH"] for r in reps]
    en_mwh = [r["pump_energy_kwh"] / 1000.0 for r in reps]
    waits = [w for r in reps for w in r["repair_wait_hours"]]
    pipe_servs = [w for r in reps for w in r.get("pipe_repair_service_hours", [])]
    pump_servs = [w for r in reps for w in r.get("pump_repair_service_hours", [])]
    hrs_counted = [max(1.0, float(r["hours_counted"])) for r in reps]
    mean_hrs = float(np.mean(hrs_counted))

    # Reliability metrics (using actual hours_counted and separating pipe vs pump populations, Defects #12 & #13)
    vol_rel = [100.0 * (1.0 - sm / max(1.0, dm)) for sm, dm in zip(short_m3, dem_m3)]
    time_cont = [100.0 * (1.0 - sh / hc) for sh, hc in zip(short_h, hrs_counted)]
    mean_breaks = float(np.mean(breaks))
    mtbf_h = round(mean_hrs / mean_breaks, 1) if mean_breaks > 0 else mean_hrs
    mttr_h = round(float(np.mean(pipe_servs)), 2) if pipe_servs else 0.0
    mean_pump_fails = float(np.mean([r.get("pump_failures_counted", 0) for r in reps]))
    pump_mtbf_h = round(mean_hrs / mean_pump_fails, 1) if mean_pump_fails > 0 else mean_hrs
    pump_mttr_h = round(float(np.mean(pump_servs)), 2) if pump_servs else 0.0
    avg_wait_h = round(float(np.mean(waits)), 3) if waits else 0.0
    crew_util = round(100.0 * float(np.mean([r["crew_busy_hours"] / max(1.0, float(r["hours_counted"])) for r in reps])) / max(1, n_crews), 3)
    affected_areas = round(float(np.mean([sum(1 for v in r["area_short_hours"].values() if v > 0) for r in reps])), 1)

    return dict(
        id=exp_id,
        group=group,
        label=label,
        description=description,
        config=dict(
            n_reps=n_reps,
            n_crews=n_crews,
            break_repair_mean_h=break_repair_mean_h,
            enable_agents=enable_agents,
            n_tankers=n_tankers if enable_agents else 0,
            **{k: v for k, v in model_kw.items()},
        ),
        shortage_hours=_stats_block(short_h),
        shortage_m3=_stats_block(short_m3),
        breaks=_stats_block(breaks),
        break_hours=_stats_block(brk_h),
        pressure_violation_h=_stats_block(p_viol),
        volumetric_reliability_pct=_stats_block(vol_rel),
        service_continuity_pct=_stats_block(time_cont),
        rh_valve_cycles=_stats_block(rh_cyc),
        pump_energy_mwh=_stats_block(en_mwh),
        mtbf_h=mtbf_h,
        mttr_h=mttr_h,
        pump_mtbf_h=pump_mtbf_h,
        pump_mttr_h=pump_mttr_h,
        avg_wait_h=avg_wait_h,
        crew_utilization_pct=crew_util,
        affected_areas_mean=affected_areas,
        raw_shortage_hours=[int(x) for x in short_h],
        raw_shortage_m3=[round(float(x), 1) for x in short_m3],
        raw_breaks=[int(x) for x in breaks],
    )


def build_statistical_figures(exps):
    by_id = {e["id"]: e for e in exps}
    base = by_id["exp_A_baseline"]

    # 1. Baseline distributions (shortage hours, unmet volume, breaks)
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.0))
    axes[0].hist(base["raw_shortage_hours"], bins=10, color="#0EA5E9", edgecolor="#0B0E14")
    axes[0].axvline(base["shortage_hours"]["mean"], color="#F43F5E", ls="--", lw=1.6, label=f"Mean {base['shortage_hours']['mean']:.1f}h")
    axes[0].set_title("Annual Shortage Hours (n=30)")
    axes[0].set_xlabel("h/yr")
    axes[0].set_ylabel("Years")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.25)

    axes[1].hist(base["raw_shortage_m3"], bins=10, color="#38BDF8", edgecolor="#0B0E14")
    axes[1].axvline(base["shortage_m3"]["mean"], color="#F43F5E", ls="--", lw=1.6, label=f"Mean {base['shortage_m3']['mean']:.0f} m3")
    axes[1].set_title("Annual Unserved Volume (n=30)")
    axes[1].set_xlabel("m3/yr")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.25)

    axes[2].hist(base["raw_breaks"], bins=range(0, max(base["raw_breaks"]) + 2), align="left", color="#F59E0B", edgecolor="#0B0E14")
    axes[2].set_title("Annual Pipe Breaks (n=30)")
    axes[2].set_xlabel("Breaks/yr")
    axes[2].grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig6_mc_distributions.png"), dpi=140)
    plt.close(fig)

    # 2. Scenario 95% CI Comparison (Baseline vs Interventions vs Stress)
    pick = [
        "exp_A_baseline",
        "exp_F_agents_on",
        "exp_G_demand_aware",
        "exp_J_combined_ops",
        "exp_E_crews_3",
        "exp_D_breaks_2x",
        "exp_H_combined_stress",
    ]
    sel = [by_id[k] for k in pick if k in by_id]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ys = np.arange(len(sel))
    means = [e["shortage_hours"]["mean"] for e in sel]
    errs = [e["shortage_hours"]["ci95_high"] - e["shortage_hours"]["mean"] for e in sel]
    colors = ["#64748B", "#10B981", "#0EA5E9", "#22C55E", "#38BDF8", "#F59E0B", "#EF4444"]
    ax.barh(ys, means, xerr=errs, capsize=4, color=colors[: len(sel)], alpha=0.9)
    ax.set_yticks(ys)
    ax.set_yticklabels([e["label"] for e in sel], fontsize=8.5)
    ax.set_xlabel("Mean Annual Shortage Hours (h/yr, with 95% CI)")
    ax.set_title("Scenario Comparison — Baseline vs Operational Interventions vs Combined Stress")
    ax.grid(alpha=0.25, axis="x")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig7_scenario_ci_comparison.png"), dpi=140)
    plt.close(fig)


def main():
    t0 = time.time()
    print("== Running Reproducible Experiment Suite A-J (with 95% CIs & Reliability)")
    exps = [
        # Exp A — Baseline (30 replications)
        run_experiment("exp_A_baseline", "A — Baseline", "Baseline (85.3k, Hysteresis, 2 Crews, Agents OFF)",
                       "Current 63-area system under normal operating conditions (n=30).",
                       n_reps=30, control_policy="hysteresis", dispatch_policy="fcfs"),
        # Exp B — Increased Demand
        run_experiment("exp_B_pop_110k", "B — Demand Growth", "Demand Growth: 110,000 (+29%)",
                       "Pre-cliff population growth scenario.",
                       n_reps=10, pop_scale=110000 / 85344.0),
        run_experiment("exp_B_pop_135k", "B — Demand Growth", "Demand Growth: 135,000 (+58%)",
                       "Post-cliff population growth where 405 L/s plant cannot refill tanks.",
                       n_reps=10, pop_scale=135000 / 85344.0),
        # Exp C — Pump Failure (distinguishing N+1 standby loss vs true duty-unit loss, Defect #15)
        run_experiment("exp_C_pump_p01", "C — Pump Failure", "Pump Duty Loss: P-01 (2/3 duty active, -33% cap)",
                       "Standby + 1 duty pump out at P-01 (270 L/s vs 405 L/s duty).",
                       n_reps=10, lost_duty_group="P-01"),
        run_experiment("exp_C_pump_p03", "C — Pump Failure", "Pump Duty Loss: P-03 (1/2 duty active, -50% cap)",
                       "Standby + 1 duty pump out at Al-Rehab P-03 (half Zone-3 duty capacity).",
                       n_reps=10, lost_duty_group="P-03"),
        # Exp D — Pipe Failure Scenarios
        run_experiment("exp_D_breaks_2x", "D — Pipe Failure", "Elevated Pipe Breaks (2x break rate)",
                       "Doubled pipe break rate across trunks and 11 feeders.",
                       n_reps=10, break_scale=2.0),
        run_experiment("exp_D_breaks_3x", "D — Pipe Failure", "Severe Pipe Breaks (3x break rate)",
                       "Tripled break rate testing main/feeder resilience.",
                       n_reps=10, break_scale=3.0),
        # Exp E — Repair Crew Capacity & Dispatch
        run_experiment("exp_E_crews_1", "E — Repair Capacity", "1 Repair Crew (FCFS)",
                       "Reduced staffing to 1 repair crew.",
                       n_reps=10, n_crews=1, dispatch_policy="fcfs"),
        run_experiment("exp_E_crews_3", "E — Repair Capacity", "3 Repair Crews (Severity Dispatch)",
                       "Expanded staffing to 3 crews with population-severity dispatching.",
                       n_reps=10, n_crews=3, dispatch_policy="severity"),
        # Exp F — Emergency Tanker & Household Support
        run_experiment("exp_F_agents_on", "F — Emergency Tankers", "Agents ON (HH Tanks + 4 Tankers + Dispatch)",
                       "Full Phase 10 behavioural layer (65% HH rooftop tanks + 4x20m3 tankers).",
                       n_reps=30, enable_agents=True, n_tankers=4),
        # Exp G — Smart Control Comparison
        run_experiment("exp_G_legacy", "G — Smart Control", "Legacy Control (Tight 10% Band, No T-Z1 Shave)",
                       "Original pre-Phase 5/6 control causing 2,600+ T-RH valve cycles/yr.",
                       n_reps=15, control_policy="legacy"),
        run_experiment("exp_G_demand_aware", "G — Smart Control", "Demand-Aware Night Pre-Fill Control",
                       "Pre-fills tanks during off-peak night (00:00-06:00) with 28% daytime deadband.",
                       n_reps=15, control_policy="demand_aware"),
        # Exp H — Combined Failure Scenario
        run_experiment("exp_H_combined_stress", "H — Combined Failures", "Combined Stress (110k + 2x Breaks + Power Outage)",
                       "Compounded demand growth, doubled breaks, and 4-16 h grid power loss.",
                       n_reps=10, pop_scale=110000 / 85344.0, break_scale=2.0,
                       plant_outage_hours=(4.0, 16.0)),
        # Exp I — Sensitivity (Repair Time)
        run_experiment("exp_I_repair_10h", "I — Sensitivity", "Slow Repairs (Mean 10 h vs 6 h)",
                       "Sensitivity to prolonged 10 h mean pipe repair duration.",
                       n_reps=10, break_repair_mean_h=10.0),
        # Exp J — Combined Operational Intervention
        run_experiment("exp_J_combined_ops", "J — Operational Upgrade", "Combined Upgrade (Demand-Aware + 3 Crews + 4 Tankers)",
                       "Best operational package: night pre-fill control, 3 severity-dispatched crews, HH tanks & 4 tankers.",
                       n_reps=15, control_policy="demand_aware", n_crews=3,
                       dispatch_policy="severity", enable_agents=True, n_tankers=4),
    ]

    build_statistical_figures(exps)

    # Compute area-level reliability ranking from baseline results.json if available
    res_json_path = os.path.join(RES_DIR, "results.json")
    area_reliability = []
    if os.path.exists(res_json_path):
        with open(res_json_path, encoding="utf-8") as f:
            base_res = json.load(f)
        base_hrs = max(1.0, float(base_res.get("monte_carlo", {}).get("hours_per_rep", 8760.0)))
        for aid, adata in base_res.get("monte_carlo", {}).get("areas", {}).items():
            sh = float(adata.get("short_hours_mean", 0.0))
            area_reliability.append(dict(
                id=aid,
                name_ar=adata.get("name_ar", aid),
                hayy=adata.get("hayy", ""),
                feeder=adata.get("feeder", ""),
                zone=adata.get("zone", 1),
                pop=int(adata.get("pop", 0)),
                short_hours_mean=round(sh, 2),
                short_m3_mean=round(float(adata.get("short_m3_mean", 0.0)), 1),
                pressure_hours_mean=round(float(adata.get("pressure_hours_mean", 0.0)), 2),
                min_operating_pressure=round(float(adata.get("min_operating_pressure_worst", 0.0)), 2),
                service_continuity_pct=round(100.0 * (1.0 - sh / base_hrs), 4),
            ))
        area_reliability.sort(key=lambda x: (-x["short_hours_mean"], -x["short_m3_mean"]))

    payload = dict(
        generated_at=dt.datetime.now(dt.timezone.utc).isoformat(),
        model_version=model.MODEL_VERSION,
        design_version=str(model.P.get("version", "v27")),
        runtime_s=round(time.time() - t0, 1),
        experiments=exps,
        area_reliability_ranking=area_reliability,
    )

    out_path = os.path.join(RES_DIR, "experiments.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1)
    print(f"[experiments] Completed {len(exps)} experiments in {payload['runtime_s']}s -> {out_path}")
    for e in exps:
        print(f"  {e['id']:24s}: {e['shortage_hours']['mean']:7.2f} h/yr [95% CI {e['shortage_hours']['ci95_low']:.1f}..{e['shortage_hours']['ci95_high']:.1f}] | {e['shortage_m3']['mean']:8.1f} m3/yr | rel={e['volumetric_reliability_pct']['mean']:.3f}%")
    return payload


if __name__ == "__main__":
    main()
