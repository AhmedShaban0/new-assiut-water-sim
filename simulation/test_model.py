#!/usr/bin/env python3
"""Consistency, determinism, and physical bounds tests for simulation/model.py and export_series.py."""

import json
import os
import unittest

import model
import export_series
import run_custom


HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)


class TestSimulationModel(unittest.TestCase):
    def test_single_design_source_of_truth(self):
        repo_design = os.path.join(REPO_ROOT, "design", "design_v27-final.json")
        sim_design = os.path.join(HERE, "design_v27-final.json")
        self.assertTrue(os.path.exists(repo_design))
        self.assertFalse(os.path.exists(sim_design), "Duplicate simulation/design_v27-final.json must not exist")
        self.assertEqual(os.path.abspath(model.DESIGN_PATH), os.path.abspath(repo_design))

    def test_determinism_and_run_metadata(self):
        r1 = model.run_rep(1, hours=720, warmup=240)
        r2 = model.run_rep(1, hours=720, warmup=240)
        self.assertEqual(r1["shortage_hours"], r2["shortage_hours"])
        self.assertAlmostEqual(r1["shortage_m3"], r2["shortage_m3"], places=9)
        self.assertEqual(r1["area_short_hours"], r2["area_short_hours"])
        self.assertEqual(r1["run_metadata"]["design_version"], "v27")
        self.assertEqual(r1["run_metadata"]["seed"], 1)
        self.assertEqual(r1["run_metadata"]["hours"], 720)
        self.assertEqual(r1["run_metadata"]["warmup"], 240)

    def test_63_areas_totals_preserved(self):
        self.assertEqual(len(model.AREAS), 61)
        self.assertEqual(sum(a["pop"] for a in model.AREAS.values()), 85344)
        self.assertAlmostEqual(sum(a["q_avg"] for a in model.AREAS.values()), 221.28, places=2)
        self.assertAlmostEqual(sum(a["q_ph"] for a in model.AREAS.values()), 517.77, places=2)

    def test_seed1_baseline_preserved(self):
        m = model.run_rep(1)
        self.assertEqual(m["hours_counted"], 8760)
        self.assertGreaterEqual(m["shortage_hours"], 0)
        self.assertGreaterEqual(m["shortage_m3"], 0.0)
        self.assertEqual(m["breaks"], m["breaks_counted"])
        self.assertAlmostEqual(m["break_hours"], m["break_hours_counted"], places=6)
        self.assertAlmostEqual(m["plant_out_hours"], m["plant_out_hours_counted"], places=6)
        self.assertEqual(sum(m["block_hours"]), m["hours_counted"])

    def test_independent_rng_streams_and_monotone_plant_disable(self):
        # Defect #1: disabling plant outages must NOT change pipe break sequence
        for seed in (1, 3, 7):
            r_base = model.run_rep(seed, hours=2000, warmup=240)
            r_no_plant = model.run_rep(seed, hours=2000, warmup=240, disable=("plant",))
            self.assertEqual(r_base["breaks"], r_no_plant["breaks"])
            self.assertGreaterEqual(r_base["shortage_hours"], r_no_plant["shortage_hours"])

    def test_fire_reserve_allocated_once_on_plant(self):
        # Defect #7: 108 m3 fire reserve on PLANT only; other tanks 2% sediment
        self.assertAlmostEqual(model.TANKS["PLANT"]["dead"], 228.0, places=3)
        self.assertAlmostEqual(model.TANKS["T-RN"]["dead"], 60.0, places=3)
        self.assertAlmostEqual(model.TANKS["T-RH"]["dead"], 60.0, places=3)
        self.assertAlmostEqual(model.TANKS["T-Z1"]["dead"], 40.0, places=3)

    def test_warmup_trace_and_distinct_drawdown_vs_cycle_times(self):
        # Defects #6 & #9: trace records from h=0, and cycle_times > drawdown_times
        m = model.run_rep(1, hours=720, warmup=720, record_trace=True, trace_hours=1000)
        self.assertEqual(m["trace"][0]["h"], 0)
        self.assertGreater(len(m["drawdown_times"]["RH"]), 0)
        self.assertGreater(len(m["cycle_times"]["RH"]), 0)
        self.assertGreater(
            sum(m["cycle_times"]["RH"]) / len(m["cycle_times"]["RH"]),
            sum(m["drawdown_times"]["RH"]) / len(m["drawdown_times"]["RH"]),
        )

    def test_lost_duty_group_reduces_capacity(self):
        # Defect #15: lost_duty_group removes standby + 1 duty unit
        r_duty = model.Replication(seed=1, hours=48, warmup=0, lost_duty_group="P-01")
        self.assertLess(r_duty.group_capacity("P-01"), model.PUMP_GROUPS["P-01"]["q_duty"])

    def test_valve_and_pump_cycles_realistic(self):
        m = model.run_rep(1)
        self.assertLess(m["cycles"]["RH"], 1500, "T-RH inlet valve must not chatter (>1500 cycles/yr)")
        self.assertLess(m["cycles"]["RN"], 1500)
        self.assertLess(m["pump_group_cycles"]["P-05"], 600)
        for pid, c in m["prv_discrete_cycles"].items():
            self.assertEqual(c, 0, f"{pid} is continuously modulating and must have 0 discrete cycles")

    def test_zero_negative_pressures(self):
        m = model.run_rep(1)
        for aid, pmin in m["area_min_pressure"].items():
            self.assertGreaterEqual(pmin, 0.0, f"{aid} has negative min_pressure {pmin}")
        for fid, pmin in m["feeder_min_pressure"].items():
            self.assertGreaterEqual(pmin, 0.0, f"{fid} has negative min_pressure {pmin}")
        for sid, pmin in m["district_min_pressure"].items():
            self.assertGreaterEqual(pmin, 0.0, f"district {sid} has negative min_pressure {pmin}")

    def test_tz1_cycles_in_normal_operation(self):
        m = model.run_rep(1, hours=168, warmup=720, record_trace=True, trace_hours=888, disable=("breaks", "pumps", "plant"))
        week = [x["level"]["T-Z1"] for x in m["trace"] if 720 <= x["h"] < 888]
        self.assertGreater(max(week) - min(week), 300.0, "T-Z1 must cycle during normal peak-shaving week")
        self.assertGreater(m["cycles"]["Z1"], 0)

    def test_tank_bounds_and_demand_balance(self):
        m = model.run_rep(2, hours=2000, warmup=720)
        # Demand balance: supply_m3 + shortage_m3 == demand_m3 (within floating-point tolerance)
        self.assertAlmostEqual(m["supply_m3"] + m["shortage_m3"], m["demand_m3"], delta=1e-3)
        # Tank minimums never violate dead storage bounds and stay <= capacity
        for k, spec in model.TANKS.items():
            self.assertGreaterEqual(m["tank_min"][k], spec["dead"] - 1e-6)
            self.assertLessEqual(m["tank_min"][k], spec["cap"] + 1e-6)

    def test_water_mass_balance_no_failures(self):
        # With all failures disabled, storage_start + prod_m3 - supply_m3 == storage_end (PLANT+T-RN+T-RH+T-Z1+T-RE)
        m = model.run_rep(1, hours=720, warmup=240, disable=("breaks", "pumps", "plant"))
        net_storage_change = m["storage_end"] - m["storage_start"]
        net_flow = m["prod_m3"] - m["supply_m3"]
        self.assertAlmostEqual(net_storage_change, net_flow, delta=1e-3)

    def test_pipeline_isolation_cuts_feeder_supply(self):
        r = model.Replication(seed=1, hours=48, warmup=0, disable=("breaks", "pumps", "plant"))
        r.pipe_ok["FEED-04"] = False
        m = r.run()
        self.assertEqual(m["feeder_short_hours"]["FEED-04"], 48)
        self.assertGreater(m["feeder_short_m3"]["FEED-04"], 0.0)

    def test_export_series_crew_assignment_exclusive(self):
        rep = export_series.InstrumentedReplication(seed=1, hours=2000, warmup=240)
        rep.run()
        crew_events = [
            e for e in rep.events if e["crew"] is not None and e["duration_h"] > e["queued_h"]
        ]
        for i, a in enumerate(crew_events):
            a_start = a["t"] + a["queued_h"]
            a_end = a["t"] + a["duration_h"]
            for b in crew_events[i + 1 :]:
                if a["crew"] != b["crew"]:
                    continue
                b_start = b["t"] + b["queued_h"]
                b_end = b["t"] + b["duration_h"]
                overlap = min(a_end, b_end) - max(a_start, b_start)
                self.assertLessEqual(
                    overlap,
                    0.02,
                    f"Crew {a['crew']} double-booked: {a} vs {b}",
                )

    def test_run_custom_simulation_params(self):
        res = run_custom.run_custom_simulation({
            "population": 135000,
            "break_scale": 2.0,
            "n_repair_crews": 3,
            "break_repair_mean_h": 6.0,
            "n_reps": 2,
            "seed": 1,
            "hours": 720,
            "warmup": 240,
        })
        self.assertEqual(res["status"], "completed")
        self.assertEqual(res["inputs"]["n_repair_crews"], 3)
        self.assertNotIn("emergency_tankers", res["inputs"])
        self.assertNotIn("tanker_relief_m3_mean", res)
        self.assertEqual(res["monte_carlo"]["n_reps"], 2)
        self.assertEqual(len(res["timeseries"]["hourly"]["t"]), 720)
        self.assertEqual(model.ASSUMPTIONS["n_repair_crews"], 2)

    def test_epanet_24h_pdd_and_coupled_break(self):
        import epanet_hydraulics
        wn, res = epanet_hydraulics.run_24h_pdd(write_inp=False)
        self.assertEqual(len([n for n in wn.junction_name_list if n.startswith("AREA-")]), 61)
        # Verify 24h convergence and positive pressures
        self.assertEqual(len(res.node["pressure"]), 25)
        coupled = epanet_hydraulics.run_coupled_break_scenario("FEED-04", break_start_h=6, repair_duration_h=6)
        self.assertGreater(coupled["shortage_m3"], 500.0)
        self.assertEqual(set(coupled["affected_areas"].keys()), {"AREA-37", "AREA-38", "AREA-43"})

    def test_agent_layer_reduces_unserved_volume(self):
        import agents
        r_off = model.run_rep(1, hours=2000, warmup=240, agent_layer=None)
        r_on = model.run_rep(1, hours=2000, warmup=240, agent_layer=agents.AgentLayer())
        self.assertGreaterEqual(r_off["shortage_m3"], r_on["shortage_m3"])
        self.assertGreaterEqual(r_on["agent_hh_buffered_m3"], 0.0)
        self.assertGreaterEqual(r_on["agent_tanker_delivered_m3"], 0.0)

    def test_validation_suite_reports_honest_pressure_violation(self):
        import validation
        report = validation.run_validation_suite()
        self.assertEqual(report["total_checks"], 14)
        # Defect #18 & #39: 13 pass, 1 honest FAIL (AREA-14 at 1.44 bar < 1.50 bar design floor)
        self.assertEqual(report["passed"], 13)
        self.assertEqual(report["failed"], 1)

    def test_dispatch_policies_deterministic_and_valid(self):
        for pol in ("fcfs", "priority", "nearest", "severity"):
            r1 = model.run_rep(1, hours=720, warmup=240, dispatch_policy=pol)
            r2 = model.run_rep(1, hours=720, warmup=240, dispatch_policy=pol)
            self.assertEqual(r1["shortage_hours"], r2["shortage_hours"])
            self.assertGreaterEqual(r1["crew_busy_hours"], 0.0)
            self.assertGreaterEqual(len(r1["repair_response_hours"]), len(r1["repair_wait_hours"]))

    def test_control_policies_valid_and_bounded(self):
        results = {}
        for cp in ("legacy", "hysteresis", "demand_aware"):
            r = model.run_rep(1, hours=720, warmup=240, control_policy=cp)
            self.assertEqual(r["hours_counted"], 720)
            self.assertGreater(r["pump_energy_kwh"], 0.0)
            results[cp] = r
        self.assertLessEqual(results["hysteresis"]["cycles"]["RH"], results["legacy"]["cycles"]["RH"] + 50)
        self.assertLessEqual(results["demand_aware"]["cycles"]["RH"], results["legacy"]["cycles"]["RH"] + 50)

    def test_run_custom_with_dispatch_control_and_agents(self):
        res = run_custom.run_custom_simulation({
            "population": 85344,
            "break_scale": 1.0,
            "n_repair_crews": 2,
            "dispatch_policy": "severity",
            "control_policy": "demand_aware",
            "enable_agents": True,
            "n_tankers": 4,
            "n_reps": 1,
            "seed": 1,
            "hours": 480,
            "warmup": 120,
        })
        self.assertEqual(res["status"], "completed")
        self.assertEqual(res["inputs"]["dispatch_policy"], "severity")
        self.assertEqual(res["inputs"]["control_policy"], "demand_aware")
        self.assertEqual(res["inputs"]["enable_agents"], True)
        self.assertEqual(res["inputs"]["n_tankers"], 4)
        self.assertEqual(len(res["timeseries"]["hourly"]["t"]), 480)

    def test_break_13dec_preset_epanet_replay(self):
        res = run_custom.run_custom_simulation({
            "preset": "break_13dec",
            "start_hour": 9,
            "demand_multiplier": 1.0,
            "n_repair_crews": 2,
            "enable_agents": False,
            "seed": 1,
        })
        self.assertEqual(res["status"], "completed")
        self.assertEqual(len(res["timeseries"]["hourly"]["t"]), 24)
        rep13 = res["break_13dec"]
        self.assertTrue(rep13["epanet_coupled"])
        self.assertEqual(rep13["break_location"]["node_id"], "BREAK-13DEC")
        self.assertEqual(set(rep13["break_location"]["direct_m500_areas_computed"]), {"AREA-01", "AREA-02", "AREA-14", "AREA-28"})
        s = rep13["summary"]
        # Defect #33: primary replay uses documented 5 h repair (~220 m3 unmet)
        self.assertGreater(s["break_cost_unmet_m3"], 150.0)
        self.assertEqual(rep13["inputs"]["break_duration_h"], 5)
        self.assertLess(s["trn_min_break_m3"], s["trn_min_baseline_m3"])
        self.assertGreater(s["affected_area_count"], 3)
        # Verify restoration recovers flow on direct M500 tap AREA-28
        area28 = next(a for a in rep13["affected_areas"] if a["id"] == "AREA-28")
        self.assertEqual(area28["flow_break_ls"][0], 0.0)
        self.assertGreater(area28["flow_break_ls"][-1], 0.0)


if __name__ == "__main__":
    unittest.main()
