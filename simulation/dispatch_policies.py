#!/usr/bin/env python3
"""
Phase 2 — Repair Crew Dispatching & Emergency Water Tanker Comparison.

Compares 4 queueing/dispatching policies on identical paired seeds:
  1. fcfs     — First Come, First Served
  2. priority — Asset tier priority (Trunks > Pumps > Feeders)
  3. nearest  — Nearest available crew by Haversine travel time from Plant depot
  4. severity — Highest affected population prioritized first

Evaluated at both baseline break rate (1x) and high-stress break rate (3x, 1 crew)
so queueing contention is directly observed, plus emergency tanker fleet sizing
(0, 2, 4, 6 tankers).

Writes simulation/results/dispatch_comparison.json and .md.
"""

import json
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import agents  # noqa: E402
import model  # noqa: E402


def _eval_dispatch(policy, n_reps=15, break_scale=1.0, n_crews=2):
    saved = model.ASSUMPTIONS["n_repair_crews"]
    model.ASSUMPTIONS["n_repair_crews"] = n_crews
    try:
        reps = [model.run_rep(s, break_scale=break_scale, dispatch_policy=policy) for s in range(1, n_reps + 1)]
    finally:
        model.ASSUMPTIONS["n_repair_crews"] = saved

    waits = [w for r in reps for w in r["repair_wait_hours"]]
    resps = [w for r in reps for w in r["repair_response_hours"]]
    servs = [w for r in reps for w in r["repair_service_hours"]]
    return dict(
        policy=policy,
        n_reps=n_reps,
        break_scale=break_scale,
        n_crews=n_crews,
        shortage_hours_mean=round(st.mean(r["shortage_hours"] for r in reps), 2),
        shortage_m3_mean=round(st.mean(r["shortage_m3"] for r in reps), 1),
        avg_wait_h=round(st.mean(waits) if waits else 0.0, 3),
        avg_response_h=round(st.mean(resps) if resps else 0.0, 3),
        avg_repair_h=round(st.mean(servs) if servs else 0.0, 2),
        total_downtime_h_yr=round(st.mean(r["break_hours_counted"] + r["pump_out_hours_counted"] for r in reps), 2),
        max_queue_len=max(r["max_queue_len"] for r in reps),
        crew_utilization_pct=round(100.0 * st.mean(r["crew_busy_hours"] for r in reps) / (n_crews * 8760.0), 3),
        unresolved_mean=round(st.mean(r["unresolved_failures"] for r in reps), 3),
    )


def _eval_tankers(n_tankers, n_reps=15):
    reps = []
    for s in range(1, n_reps + 1):
        ag = agents.AgentLayer(params={"n_tankers": n_tankers}) if n_tankers > 0 else None
        reps.append(model.run_rep(s, agent_layer=ag))
    return dict(
        n_tankers=n_tankers,
        n_reps=n_reps,
        shortage_hours_mean=round(st.mean(r["shortage_hours"] for r in reps), 2),
        shortage_m3_mean=round(st.mean(r["shortage_m3"] for r in reps), 1),
        tanker_delivered_m3_mean=round(st.mean(r["agent_tanker_delivered_m3"] for r in reps), 1),
        hh_buffered_m3_mean=round(st.mean(r["agent_hh_buffered_m3"] for r in reps), 1),
    )


def run_all(n_reps=15):
    policies = ("fcfs", "priority", "nearest", "severity")
    base_rows = [_eval_dispatch(p, n_reps=n_reps, break_scale=1.0, n_crews=2) for p in policies]
    stress_rows = [_eval_dispatch(p, n_reps=n_reps, break_scale=3.0, n_crews=1) for p in policies]
    tanker_rows = [_eval_tankers(nt, n_reps=n_reps) for nt in (0, 2, 4, 6)]

    out = dict(
        n_reps=n_reps,
        dispatch_baseline=base_rows,
        dispatch_stress_3x_1crew=stress_rows,
        tanker_fleet_comparison=tanker_rows,
    )
    json_path = os.path.join(HERE, "results", "dispatch_comparison.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    lines = [
        "# Phase 2 — Repair Crew Dispatching & Emergency Tanker Comparison",
        "",
        f"Paired Monte Carlo over `{n_reps}` fixed seeds (`1..{n_reps}`).",
        "",
        "## 1. Baseline Dispatch Policies (`break_scale = 1.0x`, `2` crews)",
        "",
        "| Policy | Shortage h/yr | Unserved m3/yr | Avg Wait (h) | Avg Response (h) | Avg Repair (h) | Max Queue | Crew Util (%) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in base_rows:
        lines.append(
            f"| `{r['policy']}` | {r['shortage_hours_mean']:.2f} | {r['shortage_m3_mean']:,.1f} | {r['avg_wait_h']:.3f} | {r['avg_response_h']:.3f} | {r['avg_repair_h']:.2f} | {r['max_queue_len']} | {r['crew_utilization_pct']:.3f}% |"
        )
    lines += [
        "",
        "## 2. High-Stress Queue Contention (`break_scale = 3.0x`, `1` crew)",
        "",
        "| Policy | Shortage h/yr | Unserved m3/yr | Avg Wait (h) | Avg Response (h) | Max Queue | Crew Util (%) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in stress_rows:
        lines.append(
            f"| `{r['policy']}` | {r['shortage_hours_mean']:.2f} | {r['shortage_m3_mean']:,.1f} | {r['avg_wait_h']:.3f} | {r['avg_response_h']:.3f} | {r['max_queue_len']} | {r['crew_utilization_pct']:.3f}% |"
        )
    lines += [
        "",
        "## 3. Emergency Water Tanker Fleet Sizing (with Household Storage + Crew Dispatch)",
        "",
        "| Tankers (20 m3 each) | Shortage h/yr | Unserved m3/yr | Tanker Relief (m3/yr) | HH Buffered (m3/yr) |",
        "|---:|---:|---:|---:|---:|",
    ]
    for r in tanker_rows:
        lines.append(
            f"| {r['n_tankers']} | {r['shortage_hours_mean']:.2f} | {r['shortage_m3_mean']:,.1f} | {r['tanker_delivered_m3_mean']:,.1f} | {r['hh_buffered_m3_mean']:,.1f} |"
        )

    lines += [
        "",
        "## Queueing Interpretation Note (Defect #16)",
        "- At baseline failure rates (~3.3 pipe breaks/yr + ~22 pump unit repairs/yr across 2 crews), crew utilization is only `~1.5%–2.0%` (`rho << 1`). The crew queue is non-binding (fixed available capacity), so `priority`, `nearest`, and `severity` produce nearly identical outcomes and differ from `fcfs` mainly by explicit travel time.",
    ]
    md_path = os.path.join(HERE, "results", "dispatch_comparison.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[dispatch] Wrote {json_path} and {md_path}")
    return out


if __name__ == "__main__":
    run_all(15)
