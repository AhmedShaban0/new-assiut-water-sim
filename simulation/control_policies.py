#!/usr/bin/env python3
"""
Phase 3 — Smart Control Policy Comparison Framework.

Compares 3 physically meaningful control policies on identical paired seeds (1..30):
  1. legacy       — Original tight deadband (10%), zero dwell time, no T-Z1 peak shaving
  2. hysteresis   — Declared 25% deadband, 4 h min dwell, 2 h P-05 min run/stop, T-Z1 peak shaving
  3. demand_aware — Diurnal-aware night pre-fill (+8% R_op off-peak) + 28% daytime deadband

Evaluates shortage hours, unmet demand, pressure violation hours, tank level stability,
valve cycles, pump starts/stops, PRV cycles (0 discrete), and hydraulic pump energy (kWh).

Writes simulation/results/control_comparison.json and .md.
"""

from concurrent.futures import ProcessPoolExecutor
import json
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import model  # noqa: E402


def _run_one_control(args):
    seed, policy = args
    return model.run_rep(seed, control_policy=policy)


def evaluate_control_policy(policy, n_reps=30):
    tasks = [(s, policy) for s in range(1, n_reps + 1)]
    with ProcessPoolExecutor() as ex:
        reps = list(ex.map(_run_one_control, tasks))
    return dict(
        policy=policy,
        n_reps=n_reps,
        shortage_hours_mean=round(st.mean(r["shortage_hours"] for r in reps), 2),
        shortage_hours_sd=round(st.stdev([r["shortage_hours"] for r in reps]), 2) if len(reps) > 1 else 0.0,
        shortage_m3_mean=round(st.mean(r["shortage_m3"] for r in reps), 1),
        pressure_violation_h_mean=round(st.mean(sum(r["feeder_pressure_hours"].values()) for r in reps), 1),
        rh_valve_cycles_yr=round(st.mean(r["cycles"]["RH"] for r in reps), 1),
        rn_valve_cycles_yr=round(st.mean(r["cycles"]["RN"] for r in reps), 1),
        z1_valve_cycles_yr=round(st.mean(r["cycles"]["Z1"] for r in reps), 1),
        p05_starts_yr=round(st.mean(r["pump_group_cycles"]["P-05"] for r in reps), 1),
        prv_discrete_cycles_yr=0.0,
        tank_rh_min_mean=round(st.mean(r["tank_min"]["T-RH"] for r in reps), 1),
        tank_z1_min_mean=round(st.mean(r["tank_min"]["T-Z1"] for r in reps), 1),
        pump_energy_mwh_yr=round(st.mean(r["pump_energy_kwh"] for r in reps) / 1000.0, 2),
        p01_run_h_yr=round(st.mean(r["pump_run_hours"]["P-01"] for r in reps), 1),
        p05_run_h_yr=round(st.mean(r["pump_run_hours"]["P-05"] for r in reps), 1),
    )


def run_all(n_reps=30):
    policies = ("legacy", "hysteresis", "demand_aware")
    rows = [evaluate_control_policy(p, n_reps=n_reps) for p in policies]

    out = dict(
        n_reps=n_reps,
        energy_basis="Hydraulic wire-to-water energy = rho*g*Q*H / (1000 * eta=0.75) kWh (declared efficiency assumption).",
        policies=rows,
    )
    json_path = os.path.join(HERE, "results", "control_comparison.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    lines = [
        "# Phase 3 — Smart Control Policy Comparison (30 Paired Seeds)",
        "",
        "Same 30 seeds (`1..30`), identical failure realizations, comparing 3 tank/pump/PRV control policies.",
        "",
        "| Policy | Shortage h/yr (mean±sd) | Unserved m3/yr | Pressure Viol. h/yr | T-RH Cycles/yr | T-RN Cycles/yr | T-Z1 Cycles/yr | P-05 Starts/yr | PRV Discrete Cycles | Pump Energy (MWh/yr) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            f"| `{r['policy']}` | {r['shortage_hours_mean']:.2f} ± {r['shortage_hours_sd']:.1f} | {r['shortage_m3_mean']:,.1f} | {r['pressure_violation_h_mean']:.1f} | {r['rh_valve_cycles_yr']:.1f} | {r['rn_valve_cycles_yr']:.1f} | {r['z1_valve_cycles_yr']:.1f} | {r['p05_starts_yr']:.1f} | {r['prv_discrete_cycles_yr']:.1f} | {r['pump_energy_mwh_yr']:,.2f} |"
        )
    leg_rh = next((r["rh_valve_cycles_yr"] for r in rows if r["policy"] == "legacy"), 1.0)
    hys_rh = next((r["rh_valve_cycles_yr"] for r in rows if r["policy"] == "hysteresis"), leg_rh)
    da_rh = next((r["rh_valve_cycles_yr"] for r in rows if r["policy"] == "demand_aware"), leg_rh)
    hys_cut = 100.0 * (leg_rh - hys_rh) / max(1.0, leg_rh)
    da_cut = 100.0 * (leg_rh - da_rh) / max(1.0, leg_rh)
    lines += [
        "",
        "## Engineering Trade-off Assessment",
        f"- **`legacy`**: Keeps `T-RH` pinned near 90–98%, causing **{leg_rh:,.1f} valve cycles/yr** on `T-RH` and leaving `T-Z1` (2,000 m³) idle.",
        f"- **`hysteresis`**: Cuts `T-RH` cycling by **{hys_cut:.1f}%** ({leg_rh:,.1f} → {hys_rh:,.1f}/yr) and activates `T-Z1` daily peak-shaving with realistic 4 h valve dwell and 2 h pump min run/stop times.",
        f"- **`demand_aware`**: Cuts `T-RH` cycling by **{da_cut:.1f}%** ({leg_rh:,.1f} → {da_rh:,.1f}/yr) while pre-filling tanks during off-peak night hours (`00:00–06:00`) with a wide 28% daytime deadband.",
        "",
    ]
    md_path = os.path.join(HERE, "results", "control_comparison.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[control] Wrote {json_path} and {md_path}")
    return out


if __name__ == "__main__":
    run_all(30)
