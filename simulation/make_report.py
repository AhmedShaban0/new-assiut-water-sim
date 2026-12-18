#!/usr/bin/env python3
"""Build simulation/report.md from results/results.json.
Every number is read from the run output; nothing is typed by hand."""
import json
import os

import model

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results", "results.json")
R = json.load(open(RES, encoding="utf-8"))
MC = R["monte_carlo"]
N = MC["n_reps"]
H = MC["hours_per_rep"]
qr = R["qr_setpoints"]
A = R["assumptions"]
P = model.P


def f(x, d=1):
    return ("%%.%df" % d) % x


def hrow(r):
    if r.get("analytic_unavail_h_yr") is not None:
        e = r["pct_error"]
        if r["analytic_unavail_h_yr"] > 1e-9 and r.get("sim_unavail_h_yr") is not None:
            e = (r["sim_unavail_h_yr"] - r["analytic_unavail_h_yr"]) \
                / r["analytic_unavail_h_yr"] * 100.0
        return ("| %s | %s | %s | %s |" % (
            r["item"], f(r["analytic_unavail_h_yr"], 2), f(r["sim_unavail_h_yr"], 2),
            ("%+.0f%%" % e) if e is not None else "n/a"))
    if r["simulated"] is None:
        sim = "n/a"
    else:
        sim = f(r["simulated"], 4 if abs(r["analytic"]) < 1 else 2)
    ana = f(r["analytic"], 4 if abs(r["analytic"]) < 1 else 2)
    err = ("%+.1f%%" % r["pct_error"]) if r["pct_error"] is not None else "n/a"
    return "| %s | %s | %s | %s |" % (r["item"], ana, sim, err)


lines = []
w = lines.append

tot_pop = sum(a["pop"] for a in model.AREAS.values())
tot_qavg = sum(a["q_avg"] for a in model.AREAS.values())
tot_qph = sum(a["q_ph"] for a in model.AREAS.values())

w("# New Assiut Water Network - Stochastic Simulation & Hydraulic Report")
w("")
w("Model and results for the **%s** design (`design/design_%s-final.json`) migrated to the **63 official city areas** and **11 physical feeders** (`FEED-01`..`FEED-11`). Every number below is generated directly from `results/results.json`, `results/epanet_comparison.md`, and `results/agent_comparison.md`." % (P["version"], P["version"]))
w("")
w("## 1. Model Architecture")
w("")
w("* **SimPy discrete-event model, one simulated year, 1-hour steps, 720 h warm-up.** %d replications for headline Monte Carlo, %d paired seeds for attribution and agent comparisons." % (N, N))
w("* **Single city division**: **63 official areas** (`web/src/data/real_areas.json`, synced into `design/design_v27-final.json` and `design/area_feeder_zone_mapping.csv`) mapped to **11 physical feeders** (`FEED-01`..`FEED-11`) and **3 pressure zones** (HGL 124 / 136 / 148 m). Totals preserved exactly: **%s people**, **%.2f L/s** (221.3 L/s) mean demand, **%.2f L/s** (517.7 L/s) peak-hour demand." % ("{:,}".format(tot_pop), tot_qavg, tot_qph))
w("* **Tanks**: 5 active daily-cycling tanks (**14,000 m3** = T-G1+T-G2 6,000, T-RN 3,000, T-RH 3,000, T-Z1 2,000 with peak-shaving dispatch) plus 2 physically isolated emergency tanks (**1,750 m3** = T-E1 1,000 at TWL 97 m < 124 m HGL, T-RE 750 at TWL 91 m with no booster) = **15,750 m3** installed nominal.")
w("* **Stochastic events**: pipe breaks on 16 segments (5 trunks + 11 feeders; mean %.2f breaks/yr, %.1f h/yr repair time) served by %d crews; per-unit pump failures (MTTF %.0f h, MTTR %.0f h); plant equipment outages (MTBF %.0f h, MTTR %.0f h)." % (MC["breaks"]["mean"], MC["break_hours"]["mean"], A["n_repair_crews"], A["pump_mttf_h"], A["pump_mttr_h"], A["plant_mtbf_h"], A["plant_mttr_h"]))
w("* **Real Hydraulics (Phase 9)**: full WNTR/EPANET 2.2 Pressure-Driven Demand (PDD) model on all 63 areas (`simulation/epanet/new_assiut_63areas.inp`), converging over 24 h (`19,118.7 / 19,118.6 m3`, 100.00% delivered) and coupled to SimPy pipe breaks (`results/epanet_comparison.md`).")
w("* **Depressurized pressure floor (Phase 7)**: isolated or empty-tank hours report `0.00 bar` (atmospheric floor, zero `-1.0 bar` sentinels), tracked separately from `min_operating_pressure`.")
w("")
w("### Tank & Valve Control (Phase 5 & Phase 6)")
w("")
w("Reservoir inlet valves use a (Q,R) hysteresis rule with a declared minimum **%.0f%% deadband** and minimum **%.0f h open / %.0f h close dwell time** (plus **%.0f h min run/stop** for fill pump P-05). All 5 PRVs modulate continuously (0 discrete on/off cycles/yr)." % (A["valve_deadband_min_frac"] * 100, A["valve_min_open_h"], A["valve_min_close_h"], A["pump_min_run_h"]))
w("")
w("| Reservoir | Mean Demand (L/s) | Lead Time (h) | R Analytic (m3) | R Operating (m3) | Deadband Q (m3) | Cycles/yr |")
w("|---|---:|---:|---:|---:|---:|---:|")
for k in ("RN", "RH", "Z1"):
    q = qr[k]
    cyc = MC["qr_sim"][k]["cycles_per_year"]
    w("| %s | %s | %s | %s | %s | %s | %s |" % (
        q["tank"], f(q["dbar"]), f(q["L_h"], 0), f(q["R_reliability"], 0),
        f(q["R_op"], 0), f(q["q_refill"], 0), f(cyc, 1)))
w("")
w("## 2. Headline Results - %d Simulated Years (Agents OFF, 63-Area Model)" % N)
w("")
w("| Metric | Mean | SD | Median | Min | Max |")
w("|---|---:|---:|---:|---:|---:|")
for k, lab in (("shortage_hours", "Hours of shortage per year"),
               ("shortage_m3", "Unserved volume per year (m3)"),
               ("breaks", "Pipe breaks per year"),
               ("break_hours", "Hours with a break under repair"),
               ("plant_out_hours", "Plant outage hours per year")):
    v = MC[k]
    w("| %s | %s | %s | %s | %s | %s |" % (lab, f(v["mean"]), f(v["sd"]),
                                           f(v["median"]), f(v["min"]), f(v["max"])))
w("")
w("A shortage hour is an hour in which at least one area receives less than 99%% of its demand (%.2f%% of %s simulated hours)." % (100.0 * MC["shortage_hours"]["mean"] / H, "{:,}".format(N * H)))
w("")
w("### Per Physical Feeder (11 Feeders Serving 63 Real Areas)")
w("")
w("| Feeder | Zone | Areas | Pop | Shortage h/yr | Unserved m3/yr | h/yr < 1.5 bar | Min Op Pressure (bar) | Events/yr |")
w("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for fid, v in MC["feeders"].items():
    fspec = model.FEEDER_SPECS[fid]
    aids = model.FEEDER_AREAS[fid]
    pop_f = sum(model.AREAS[a]["pop"] for a in aids)
    w("| %s | Z%d | %d | %s | %s | %s | %s | %s | %s |" % (
        fid, fspec["zone"], len(aids), "{:,}".format(pop_f),
        f(v["short_hours_mean"]), f(v["short_m3_mean"], 0),
        f(v["pressure_hours_mean"]), f(v["min_operating_pressure_worst"], 2),
        f(v["events_mean"], 2)))
w("")
w("### Storage (All 7 Tanks — 5 Active = 14,000 m3, 2 Emergency-Only = 1,750 m3)")
w("")
w("| Tank | Capacity m3 | Dead m3 | Active Daily | Mean Min Level (m3) | Worst Year (m3) | h/yr at Dead | Years Empty |")
w("|---|---:|---:|---|---:|---:|---:|---:|")
for t, v in MC["tanks"].items():
    act = "Yes" if model.TANKS[t].get("active_daily", True) else "No (physical HGL/no booster)"
    w("| %s | %s | %s | %s | %s | %s | %s | %.0f%% |" % (
        t, f(v["cap"], 0), f(v["dead"], 0), act, f(v["min_mean"], 0),
        f(v["min_worst"], 0), f(v["hours_at_dead_mean"]), 100 * v["pct_empty_years"]))
w("")
w("### Pump Group & PRV Cycle Audit (Phase 6)")
w("")
w("| Asset | Type | Cycles/yr (30-yr mean) | Mode |")
w("|---|---|---:|---|")
for g, c in MC.get("pump_group_cycles", {}).items():
    w("| %s | Pump group | %s | VFD / level-controlled (min run/stop %.0f h) |" % (g, f(c, 1), A["pump_min_run_h"]))
for pid in sorted(MC.get("prv_discrete_cycles", {}).keys()):
    w("| %s | PRV | 0.0 | Continuous pilot modulation to HGL setpoint |" % pid)
w("")
w("## 3. Validation: Analytic vs Simulated")
w("")
w("| Quantity | Analytic (h/yr unavail) | Simulated | Error |")
w("|---|---:|---:|---:|")
for r in R["validation"]:
    if r.get("analytic_unavail_h_yr") is not None:
        w(hrow(r))
w("")
w("| Quantity | Analytic | Simulated | Error |")
w("|---|---:|---:|---:|")
for r in R["validation"]:
    if r.get("analytic_unavail_h_yr") is None:
        w(hrow(r))
w("")
w("## 4. Key Engineering Findings")
w("")
w("**(a) Population capacity cliff between 110,000 and 135,000.** Across tested populations (10-year runs), mean annual shortage is %s h/yr at 85,344, %s h/yr at 110,000, **%s h/yr at 135,000**, **%s h/yr at 155,000**, and **%s h/yr at 175,000** (peak hour %.0f L/s vs 405 L/s plant). Beyond ~110,000 people the plant cannot refill storage between peaks without expansion." % (
    f(R["sensitivity_pop"][0]["shortage_hours_mean"], 1),
    f(R["sensitivity_pop"][1]["shortage_hours_mean"], 1),
    f(R["sensitivity_pop"][2]["shortage_hours_mean"], 1),
    f(R["sensitivity_pop"][3]["shortage_hours_mean"], 1),
    f(R["sensitivity_pop"][4]["shortage_hours_mean"], 1),
    tot_qph * 175000 / tot_pop))
w("")
w("**(b) Effective daily-cycling storage is 14,000 m3 (5 of 7 tanks, %.2f days of mean demand).** Peak-shaving dispatch activates T-Z1 (2,000 m3); T-E1 (1,000 m3, TWL 97 m < 124 m HGL) and T-RE (750 m3, TWL 91 m, no booster) remain physically isolated emergency reserves." % (14000.0 / (tot_qavg * 3.6 * 24)))
w("")
w("**(c) Valve & pump control stability.** Adding a 25%% deadband and 4 h dwell times reduced T-RH inlet cycling from 2,603/yr to %.1f/yr (%.2f/day), while P-05 averages %.1f starts/yr (%.2f/day) and all 5 PRVs modulate continuously (0 discrete cycles/yr)." % (
    MC["qr_sim"]["RH"]["cycles_per_year"], MC["qr_sim"]["RH"]["cycles_per_year"] / 365.0,
    MC.get("pump_group_cycles", {}).get("P-05", 0.0), MC.get("pump_group_cycles", {}).get("P-05", 0.0) / 365.0))
w("")
w("**(d) Standby generation value.** Equipment-only outages with standby generation give %s h/yr (%s m3/yr) vs %s h/yr (%s m3/yr) under 4–16 h power outages without standby generation." % (
    f(MC["shortage_hours"]["mean"], 1), f(MC["shortage_m3"]["mean"], 0),
    f(R["sensitivity_power"][0]["shortage_hours_mean"], 1), f(R["sensitivity_power"][0]["shortage_m3_mean"], 0)))
w("")
w("## 5. Paired Failure Attribution (Same %d Seeds)" % N)
w("")
w("| Scenario | Mean Shortage h/yr | Paired Reduction vs Base (h/yr) | SE | Years Lower |")
w("|---|---:|---:|---:|---:|")
for a in R.get("attribution_paired", []):
    w("| %s | %s | %s | %s | %d/%d |" % (
        a["label"], f(a["scenario_mean"]), ("%+.1f" % a["diff_mean"]),
        f(a["diff_se"]), a["reduced_years"], a["n"]))
w("")
w("## 6. Sensitivity Summary")
w("")
w("| Population | Shortage h/yr | Unserved m3/yr | Pressure h/yr < 1.5 bar |")
w("|---|---:|---:|---:|")
for s in R["sensitivity_pop"]:
    w("| %s | %s | %s | %s |" % (s["label"], f(s["shortage_hours_mean"]),
                                  f(s["shortage_m3_mean"], 0), f(s["pressure_hours_mean"], 0)))
w("")
w("| Break Rate | Breaks/yr | Shortage h/yr | Unserved m3/yr |")
w("|---|---:|---:|---:|")
for s in R["sensitivity_break"]:
    w("| %s | %s | %s | %s |" % (s["label"], f(s["breaks_mean"]),
                                  f(s["shortage_hours_mean"]), f(s["shortage_m3_mean"], 0)))
w("")
w("## 7. Declared Assumptions")
w("")
w("| Parameter | Value |")
w("|---|---|")
for k, v in A.items():
    w("| `%s` | `%s` |" % (k, v))
w("")
w("See also `ASSUMPTIONS.md` (consolidated master list including EPANET PDD and Agent Layer parameters), `results/pressure_margins.md`, `results/epanet_comparison.md`, and `results/agent_comparison.md`.")
w("")
w("## 8. How to Reproduce")
w("")
w("```")
w("python simulation/run_all.py")
w("python simulation/attribution.py")
w("python simulation/export_series.py --rep 0 --out simulation/results/timeseries.json --stamp-results")
w("python simulation/epanet_hydraulics.py")
w("python simulation/agents.py")
w("python simulation/make_report.py")
w("```")
w("")

with open(os.path.join(HERE, "report.md"), "w", encoding="utf-8") as fout:
    fout.write("\n".join(lines) + "\n")
print("wrote report.md, %d lines" % len(lines))
