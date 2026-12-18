#!/usr/bin/env python3
"""
Phase 10: Agent Layer on top of Hydraulics + Failures.

Implements three interacting behavioural agent groups across all 63 real areas:
1. HouseholdAgents: rooftop/ground storage tanks that buffer outages and draw
   post-outage refill demand when pressurized supply returns.
2. WaterTankerAgents: municipal tanker fleet dispatched to areas with prolonged
   outages (>= threshold hours), prioritized by affected population.
3. RepairCrewDispatch: dispatch mobilization & priority trunk/pump expedition.

Every behavioural parameter is explicitly declared in AGENT_ASSUMPTIONS with its basis.
"""

import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import model  # noqa: E402

AGENT_ASSUMPTIONS = {
    "hh_storage_hours_of_mean_demand": 4.0,
    "hh_storage_basis": "Declared assumption: typical Egyptian urban residential rooftop tank (~4 h mean demand, ~33 L/capita).",
    "hh_adoption_frac": 0.65,
    "hh_adoption_basis": "Declared assumption: 65% of residential households maintain local storage tanks.",
    "hh_refill_rate_frac_of_mean": 0.35,
    "hh_refill_basis": "Declared assumption: post-outage tank refill adds up to 35% of mean area demand per hour until full.",
    "n_tankers": 4,
    "tanker_capacity_m3": 20.0,
    "tanker_turnaround_h": 2.0,
    "tanker_dispatch_threshold_h": 2,
    "tanker_basis": "Declared assumption: 4 municipal 20 m3 water tankers at 2 h round-trip (40 m3/h max fleet relief), dispatched after >=2 consecutive shortage hours, prioritized by population.",
    "crew_mobilization_h": 0.5,
    "crew_priority_factor": 0.85,
    "crew_priority_assets": ("MAN-01", "T1-A", "T1-B", "M500", "H900", "P-01", "P-02", "P-03"),
    "crew_dispatch_basis": "Declared assumption: 0.5 h field mobilization travel time; 0.85x expedited repair factor on primary trunks and main pump stations via pre-staged spares/overtime.",
}


class AgentLayer:
    """Stateful behavioural agent layer plugged into model.Replication."""

    def __init__(self, areas=None, params=None):
        self.areas = areas or model.AREAS
        self.p = dict(AGENT_ASSUMPTIONS)
        if params:
            self.p.update(params)

        # Household storage state per area (m3)
        self.hh_cap = {}
        self.hh_lvl = {}
        self.outage_streak = {}
        for aid, a in self.areas.items():
            if a["pop"] > 0 and a["q_avg"] > 0:
                cap = a["q_avg"] * 3.6 * self.p["hh_storage_hours_of_mean_demand"] * self.p["hh_adoption_frac"]
            else:
                cap = 0.0
            self.hh_cap[aid] = cap
            self.hh_lvl[aid] = cap  # start full
            self.outage_streak[aid] = 0

        self.fleet_rate_m3h = (
            self.p["n_tankers"] * self.p["tanker_capacity_m3"] / max(0.1, self.p["tanker_turnaround_h"])
        )
        self._priority_set = set(self.p["crew_priority_assets"])

    def adjust_repair_time(self, asset_id, base_repair_h):
        """Apply crew mobilization time and priority trunk/pump expedition."""
        if asset_id in self._priority_set:
            return self.p["crew_mobilization_h"] + base_repair_h * self.p["crew_priority_factor"]
        return self.p["crew_mobilization_h"] + base_repair_h

    def apply_refill_demand(self, base_dem_area):
        """
        Add post-outage household tank refill demand for areas that are NOT currently
        in an active outage streak and have depleted rooftop storage.
        Returns (adjusted_demand_ls_dict, total_refill_requested_m3).
        """
        out = {}
        tot_refill_m3 = 0.0
        rate_frac = self.p["hh_refill_rate_frac_of_mean"]
        for aid, d_ls in base_dem_area.items():
            cap = self.hh_cap[aid]
            deficit_m3 = cap - self.hh_lvl[aid]
            if cap > 0 and deficit_m3 > 1e-6 and self.outage_streak[aid] == 0:
                max_refill_m3 = self.areas[aid]["q_avg"] * 3.6 * rate_frac
                refill_m3 = min(deficit_m3, max_refill_m3)
                out[aid] = d_ls + refill_m3 / 3.6
                tot_refill_m3 += refill_m3
            else:
                out[aid] = d_ls
        return out, tot_refill_m3

    def mitigate_shortage(self, dem_area, served_area, unmet_area):
        """
        1. If an area received surplus above base demand (refill), credit household tank.
        2. If an area has unmet demand, draw from household storage first.
        3. Dispatch water tankers to remaining unmet areas with streak >= threshold,
           prioritized by population.
        Returns (effective_unmet_ls_dict, hh_buffered_m3, tanker_delivered_m3).
        """
        eff_unmet = {}
        hh_buffered_m3 = 0.0
        tanker_delivered_m3 = 0.0

        # Step 1 & 2: Household storage draw / refill
        for aid, u_ls in unmet_area.items():
            cap = self.hh_cap[aid]
            if u_ls > 1e-6:
                self.outage_streak[aid] += 1
                u_m3 = u_ls * 3.6
                draw_m3 = min(u_m3, self.hh_lvl[aid]) if cap > 0 else 0.0
                self.hh_lvl[aid] -= draw_m3
                hh_buffered_m3 += draw_m3
                eff_unmet[aid] = max(0.0, (u_m3 - draw_m3) / 3.6)
            else:
                self.outage_streak[aid] = 0
                # Refill household tank if depleted and supply was fully met
                if cap > 0 and self.hh_lvl[aid] < cap:
                    max_refill_m3 = self.areas[aid]["q_avg"] * 3.6 * self.p["hh_refill_rate_frac_of_mean"]
                    add_m3 = min(cap - self.hh_lvl[aid], max_refill_m3)
                    self.hh_lvl[aid] += add_m3
                eff_unmet[aid] = 0.0

        # Step 3: Water tanker dispatch (prioritize highest-population affected areas)
        thresh = self.p["tanker_dispatch_threshold_h"]
        eligible = [
            aid for aid, u_ls in eff_unmet.items()
            if u_ls > 1e-6 and self.outage_streak[aid] >= thresh and self.areas[aid]["pop"] > 0
        ]
        if eligible:
            eligible.sort(key=lambda aid: self.areas[aid]["pop"], reverse=True)
            rem_fleet_m3 = self.fleet_rate_m3h
            for aid in eligible:
                if rem_fleet_m3 <= 1e-6:
                    break
                need_m3 = eff_unmet[aid] * 3.6
                deliver_m3 = min(need_m3, rem_fleet_m3)
                rem_fleet_m3 -= deliver_m3
                tanker_delivered_m3 += deliver_m3
                eff_unmet[aid] = max(0.0, (need_m3 - deliver_m3) / 3.6)

        return eff_unmet, hh_buffered_m3, tanker_delivered_m3


def run_paired_comparison(n_reps=30):
    """Run paired Monte Carlo (same seeds 1..n_reps) with agents OFF vs ON."""
    seeds = list(range(1, n_reps + 1))
    off_reps = [model.run_rep(s, agent_layer=None) for s in seeds]
    on_reps = [model.run_rep(s, agent_layer=AgentLayer()) for s in seeds]

    off_h = [r["shortage_hours"] for r in off_reps]
    on_h = [r["shortage_hours"] for r in on_reps]
    off_m3 = [r["shortage_m3"] for r in off_reps]
    on_m3 = [r["shortage_m3"] for r in on_reps]

    dh = [b - a for a, b in zip(off_h, on_h)]
    dm3 = [b - a for a, b in zip(off_m3, on_m3)]
    hh_buf = [r["agent_hh_buffered_m3"] for r in on_reps]
    hh_ref = [r["agent_hh_refill_m3"] for r in on_reps]
    tk_del = [r["agent_tanker_delivered_m3"] for r in on_reps]

    summary = dict(
        n_reps=n_reps,
        off_shortage_h_mean=st.mean(off_h),
        on_shortage_h_mean=st.mean(on_h),
        diff_shortage_h_mean=st.mean(dh),
        diff_shortage_h_se=(st.stdev(dh) / (n_reps ** 0.5)) if n_reps > 1 else 0.0,
        off_shortage_m3_mean=st.mean(off_m3),
        on_shortage_m3_mean=st.mean(on_m3),
        diff_shortage_m3_mean=st.mean(dm3),
        hh_buffered_m3_mean=st.mean(hh_buf),
        hh_refill_m3_mean=st.mean(hh_ref),
        tanker_delivered_m3_mean=st.mean(tk_del),
    )

    lines = [
        "# Phase 10: Agent Layer On vs Off Comparison (30 Paired Seeds)",
        "",
        "Paired Monte Carlo over seeds `1..30` (1 simulated year + 720 h warm-up per replication) comparing the 63-area hydraulic/failure model with **Agents OFF** vs **Agents ON**.",
        "",
        "## 1. Declared Behavioural Parameters",
        "",
        "| Parameter | Value | Basis |",
        "|---|---|---|",
        f"| Household rooftop storage | `{AGENT_ASSUMPTIONS['hh_storage_hours_of_mean_demand']} h` mean demand | {AGENT_ASSUMPTIONS['hh_storage_basis']} |",
        f"| Household tank adoption | `{AGENT_ASSUMPTIONS['hh_adoption_frac']*100:.0f}%` of residential areas | {AGENT_ASSUMPTIONS['hh_adoption_basis']} |",
        f"| Post-outage refill surge | `{AGENT_ASSUMPTIONS['hh_refill_rate_frac_of_mean']*100:.0f}%` of mean demand/h | {AGENT_ASSUMPTIONS['hh_refill_basis']} |",
        f"| Water tanker fleet | `{AGENT_ASSUMPTIONS['n_tankers']} x {AGENT_ASSUMPTIONS['tanker_capacity_m3']:.0f} m3` (2 h turnaround = `40 m3/h`, threshold >= `{AGENT_ASSUMPTIONS['tanker_dispatch_threshold_h']} h`) | {AGENT_ASSUMPTIONS['tanker_basis']} |",
        f"| Repair crew dispatch | `+{AGENT_ASSUMPTIONS['crew_mobilization_h']} h` mobilization; `{AGENT_ASSUMPTIONS['crew_priority_factor']}x` expedited factor on trunks/main pumps | {AGENT_ASSUMPTIONS['crew_dispatch_basis']} |",
        "",
        "## 2. Paired Results (Same 30 Seeds: 1..30)",
        "",
        "| Metric | Agents OFF | Agents ON | Paired Change (ON - OFF) |",
        "|---|---:|---:|---:|",
        f"| Mean shortage hours / year | {summary['off_shortage_h_mean']:.2f} h/yr | {summary['on_shortage_h_mean']:.2f} h/yr | {summary['diff_shortage_h_mean']:+.2f} +/- {summary['diff_shortage_h_se']:.2f} h/yr |",
        f"| Mean unserved volume / year | {summary['off_shortage_m3_mean']:,.1f} m3/yr | {summary['on_shortage_m3_mean']:,.1f} m3/yr | {summary['diff_shortage_m3_mean']:+,.1f} m3/yr |",
        f"| Household rooftop storage buffered | 0.0 m3/yr | {summary['hh_buffered_m3_mean']:,.1f} m3/yr | +{summary['hh_buffered_m3_mean']:,.1f} m3/yr |",
        f"| Post-outage household refill demand | 0.0 m3/yr | {summary['hh_refill_m3_mean']:,.1f} m3/yr | +{summary['hh_refill_m3_mean']:,.1f} m3/yr |",
        f"| Emergency water tanker relief | 0.0 m3/yr | {summary['tanker_delivered_m3_mean']:,.1f} m3/yr | +{summary['tanker_delivered_m3_mean']:,.1f} m3/yr |",
        "",
    ]

    out_path = os.path.join(HERE, "results", "agent_comparison.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Wrote {out_path}")
    for k, v in summary.items():
        print(f"  {k}: {v:.2f}" if isinstance(v, float) else f"  {k}: {v}")
    return summary


if __name__ == "__main__":
    run_paired_comparison(30)
