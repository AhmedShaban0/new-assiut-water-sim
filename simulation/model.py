#!/usr/bin/env python3
"""
New Assiut water network - stochastic capacity simulation (SimPy).

Operates natively on the 63 official city areas (from design/design_v27-final.json
-> "areas", synced with web/src/data/real_areas.json) and the 11 physical feeders
(FEED-01..FEED-11) across the 3 pressure zones (HGL 124 / 136 / 148 m).

Every network number (tank volumes, pump group capacities, feeder diameters and
lengths, zone HGLs, populations, peak factors, fire flow) is read from
design/design_v27-final.json. Everything NOT in that file is declared in
ASSUMPTIONS below.
"""

import hashlib
import json
import math
import os
import random

import simpy


def _stream_rng(seed, stream_key):
    """Deterministic independent PRNG stream derived via SHA-256 (process-independent)."""
    digest = hashlib.sha256(f"{seed}:{stream_key}".encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))

# Single source of truth: $DESIGN_PATH, else ../design/design_v27-final.json
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_HERE)
DESIGN_PATH = os.environ.get("DESIGN_PATH") or os.path.join(_REPO_ROOT, "design", "design_v27-final.json")
with open(DESIGN_PATH, "r", encoding="utf-8") as _design_file:
    D = json.load(_design_file)

AREAS = {a["id"]: a for a in D["areas"]}
FEEDER_SPECS = {f["id"]: f for f in D["physical_feeders"]}
DISTRICTS = D["districts"]
P = D["params"]
MODEL_VERSION = "simpy-v28.0-63areas"

# Map each feeder to its served real areas
FEEDER_AREAS = {fid: [] for fid in FEEDER_SPECS}
for _a in D["areas"]:
    FEEDER_AREAS[_a["feeder"]].append(_a["id"])

M_PER_BAR = 10.197

# --------------------------------------------------------------------------
# ASSUMPTIONS - everything here is a declared assumption, not a published figure.
# --------------------------------------------------------------------------
ASSUMPTIONS = {
    "tank_depth_m": {"PLANT": 4.0, "T-RN": 4.0, "T-RH": 4.0, "T-Z1": 4.0,
                     "T-RE": 3.0, "T-E1": 4.0},
    # pipe break rates, breaks/km/yr: ductile iron 9.5/100 km/yr, PVC
    # 0.7/100 km/yr (used for PE100) - 1992-93 Canadian municipal survey
    # (NRC Canada, "Water mains break data on different pipe materials").
    "break_rate_ductile_per_km_yr": 0.095,
    "break_rate_pe_per_km_yr": 0.007,
    "break_repair_mean_h": 6.0,        # exponential
    "n_repair_crews": 2,
    "pump_mttf_h": 4000.0,             # per unit, calendar time
    "pump_mttr_h": 8.0,                # exponential
    "plant_mtbf_h": 1500.0,
    "plant_mttr_h": 5.0,               # equipment failures; power outages covered by 24 h fuel gen
    "plant_power_outage_h": None,      # set to (4.0, 16.0) for the no-generation scenario
    "day_factor_sd": 0.12,             # normal, clipped
    "day_factor_clip": (0.80, 1.35),
    "hour_noise_sigma": 0.10,          # lognormal, mean 1
    "pump_shutoff_factor": 1.30,
    "dead_storage_frac": 0.02,         # + fire volume
    "tz1_outlet_ls": 68.0,             # = 2 x FEED-01 peak, assumed
    "plant_outlet_hgl": 131.4,         # T1 head at the plant, design file
    # Phase 6 realistic valve & pump control assumptions (declared)
    "valve_deadband_min_frac": 0.25,   # minimum 25% tank capacity hysteresis between open & close
    "valve_close_frac": 0.98,          # close inlet valve at 98% full
    "valve_min_open_h": 4.0,           # minimum 4 h open dwell time (unless tank >= 99.5% full)
    "valve_min_close_h": 4.0,          # minimum 4 h closed dwell time (unless emergency low level)
    "pump_min_run_h": 2.0,             # minimum 2 h run time for switched fill pump P-05
    "pump_min_stop_h": 2.0,            # minimum 2 h stop time for switched fill pump P-05
    # Phase 2 repair crew dispatch assumptions (declared)
    "crew_travel_speed_kmh": 30.0,     # urban emergency truck speed from plant depot
    "crew_dispatch_setup_h": 0.25,     # 15 min dispatch mobilization
}


def _haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(math.sqrt(a))


def _build_asset_dispatch_meta():
    """Precompute asset distance from plant depot (km) and served population for dispatch policies."""
    plat, plon = float(D["plant"]["lat"]), float(D["plant"]["lon"])
    tank_by_id = {t["id"]: t for t in D["tanks"]}
    tot_pop = sum(a["pop"] for a in AREAS.values())
    meta = {
        "MAN-01": dict(dist_km=0.4, pop=tot_pop, tier=0),
        "T1-A": dict(dist_km=1.5, pop=sum(AREAS[a]["pop"] for f in ("FEED-01", "FEED-02", "FEED-03") for a in FEEDER_AREAS[f]), tier=0),
        "T1-B": dict(dist_km=1.5, pop=sum(AREAS[a]["pop"] for f in ("FEED-01", "FEED-02", "FEED-03") for a in FEEDER_AREAS[f]), tier=0),
        "M500": dict(dist_km=_haversine_km(plat, plon, tank_by_id["T-RN"]["lat"], tank_by_id["T-RN"]["lon"]),
                     pop=sum(AREAS[a]["pop"] for f in ("FEED-05", "FEED-06", "FEED-11") for a in FEEDER_AREAS[f]), tier=0),
        "H900": dict(dist_km=_haversine_km(plat, plon, tank_by_id["T-RH"]["lat"], tank_by_id["T-RH"]["lon"]),
                     pop=sum(AREAS[a]["pop"] for f in ("FEED-04", "FEED-07", "FEED-08", "FEED-09", "FEED-10") for a in FEEDER_AREAS[f]), tier=0),
        "P-01": dict(dist_km=0.1, pop=tot_pop, tier=1),
        "P-02": dict(dist_km=_haversine_km(plat, plon, tank_by_id["T-RN"]["lat"], tank_by_id["T-RN"]["lon"]),
                     pop=sum(AREAS[a]["pop"] for f in ("FEED-05", "FEED-06", "FEED-11") for a in FEEDER_AREAS[f]), tier=1),
        "P-03": dict(dist_km=_haversine_km(plat, plon, tank_by_id["T-RH"]["lat"], tank_by_id["T-RH"]["lon"]),
                     pop=sum(AREAS[a]["pop"] for f in ("FEED-04", "FEED-07", "FEED-08", "FEED-09", "FEED-10") for a in FEEDER_AREAS[f]), tier=1),
        "P-04": dict(dist_km=4.2, pop=sum(AREAS[a]["pop"] for a in FEEDER_AREAS["FEED-11"]), tier=1),
        "P-05": dict(dist_km=_haversine_km(plat, plon, tank_by_id["T-Z1"]["lat"], tank_by_id["T-Z1"]["lon"]),
                     pop=sum(AREAS[a]["pop"] for f in ("FEED-01", "FEED-02", "FEED-03") for a in FEEDER_AREAS[f]), tier=1),
    }
    for fid, aids in FEEDER_AREAS.items():
        if aids:
            lat_avg = sum(AREAS[a]["lat"] for a in aids) / len(aids)
            lon_avg = sum(AREAS[a]["lon"] for a in aids) / len(aids)
            dk = _haversine_km(plat, plon, lat_avg, lon_avg)
            pop_f = sum(AREAS[a]["pop"] for a in aids)
        else:
            dk, pop_f = 2.0, 0
        meta[fid] = dict(dist_km=dk, pop=pop_f, tier=2)
    return meta


ASSET_DISPATCH_META = _build_asset_dispatch_meta()


V_MAX_MS = float(P["criteria"]["v_max_ms"])
HGL_Z1 = float(P["zone_hgl"]["1"])
HGL_Z2 = float(P["zone_hgl"]["2"])
HGL_Z3 = float(P["zone_hgl"]["3"])


def _capacity_ls(dn_mm, v=None):
    v_eff = V_MAX_MS if v is None else float(v)
    return math.pi / 4.0 * (dn_mm / 1000.0) ** 2 * v_eff * 1000.0


def build_trunks():
    """Derive trunk and manifold segment capacities from design pipe_schedule."""
    sched = {row["id"]: row for row in D["pipe_schedule"]}
    m5_len = float(sched["M5-01"]["length_m"]) + float(sched["M5-02"]["length_m"])
    return [
        dict(id="MAN-01", dn=int(sched["MAN-01"]["dn_mm"]),
             length=float(sched["MAN-01"]["length_m"]), material="ductile", role="manifold"),
        dict(id="T1-A", dn=int(sched["T1-01"]["dn_mm"]),
             length=float(sched["T1-01"]["length_m"]), material="ductile", role="t1"),
        dict(id="T1-B", dn=int(sched["T1-02"]["dn_mm"]),
             length=float(sched["T1-02"]["length_m"]), material="ductile", role="t1"),
        dict(id="M500", dn=int(sched["M5-01"]["dn_mm"]),
             length=m5_len, material="ductile", role="m500"),
        dict(id="H900", dn=int(sched["H9-01"]["dn_mm"]),
             length=float(sched["H9-01"]["length_m"]), material="ductile", role="h900"),
    ]


def build_feeders():
    """Build the 11 physical feeder pipe segments (FEED-01..FEED-11)."""
    out = []
    for f in D["physical_feeders"]:
        mat = f.get("material") or ("ductile" if f["d_mm"] >= 300 else "pe")
        out.append(dict(id=f["id"], dn=int(f["d_mm"]),
                        length=float(f["length_m"]), material=mat,
                        role="feeder", feeder=f["id"]))
    return out


TRUNKS = build_trunks()
TRUNK_DN = {t["id"]: t["dn"] for t in TRUNKS}
FEEDERS = build_feeders()
ALL_SEGS = TRUNKS + FEEDERS


def seg_break_rate(seg, rate_scale=1.0):
    key = ("break_rate_ductile_per_km_yr" if seg["material"] == "ductile"
           else "break_rate_pe_per_km_yr")
    return ASSUMPTIONS[key] * seg["length"] / 1000.0 * rate_scale / 8760.0


def design_reorder_m3():
    """Read zone-1 numeric reorder point directly from params.tank_z1_role.reorder_m3."""
    role = P.get("tank_z1_role")
    if not isinstance(role, dict):
        return None
    val = role.get("reorder_m3")
    if isinstance(val, (int, float)) and val > 0:
        return float(val)
    return None


def diurnal_profile():
    """Hourly factors, mean 1.0, peak = kph (1.8) from the design file."""
    shape = [0.45, 0.34, 0.29, 0.27, 0.31, 0.48, 0.82, 1.52, 1.75, 1.42,
             1.06, 0.92, 0.86, 0.82, 0.83, 0.88, 0.98, 1.18, 1.46, 1.60,
             1.31, 1.02, 0.72, 0.55]
    m = sum(shape) / 24.0
    prof = [x / m for x in shape]
    k = P["kph"] / max(prof)
    prof = [x * k for x in prof]
    m2 = sum(prof) / 24.0
    return [x / m2 for x in prof]


PROFILE = diurnal_profile()


def pump_curve(q_duty, head_design):
    h0 = head_design * ASSUMPTIONS["pump_shutoff_factor"]
    a = (h0 - head_design) / q_duty ** 2
    q_max = math.sqrt(h0 / a) * 0.999
    return h0, a, q_max


PUMP_GROUPS = {}
for _p in D["pumps"]:
    PUMP_GROUPS[_p["id"]] = dict(units=int(_p["units"]), duty=int(_p["units"]) - 1,
                                 q=float(_p["q_ls"]), head=float(_p["head_m"]))
for g in PUMP_GROUPS.values():
    g["q_duty"] = g["q"] * g["duty"]
    g["h0"], g["a"], g["q_max"] = pump_curve(g["q_duty"], g["head"])

FIRE_M3 = P["criteria"]["fire_volume_m3"]


def _build_tanks():
    """Derive simulation storage reservoirs from design.tanks (T-G1 + T-G2 pooled as PLANT)."""
    by_id = {t["id"]: t for t in D["tanks"]}
    plant_cap = float(by_id["T-G1"]["m3"] + by_id["T-G2"]["m3"])
    tanks = {
        "PLANT": dict(cap=plant_cap, init=0.25 * plant_cap,
                      elev=float(by_id["T-G1"]["elev"]),
                      depth=ASSUMPTIONS["tank_depth_m"]["PLANT"],
                      active_daily=True),
        "T-RN": dict(cap=float(by_id["T-RN"]["m3"]), init=0.25 * float(by_id["T-RN"]["m3"]),
                     elev=float(by_id["T-RN"]["elev"]),
                     depth=ASSUMPTIONS["tank_depth_m"]["T-RN"],
                     active_daily=True),
        "T-RH": dict(cap=float(by_id["T-RH"]["m3"]), init=0.25 * float(by_id["T-RH"]["m3"]),
                     elev=float(by_id["T-RH"]["elev"]),
                     depth=ASSUMPTIONS["tank_depth_m"]["T-RH"],
                     active_daily=True),
        "T-Z1": dict(cap=float(by_id["T-Z1"]["m3"]), init=0.25 * float(by_id["T-Z1"]["m3"]),
                     elev=float(by_id["T-Z1"]["elev"]),
                     depth=ASSUMPTIONS["tank_depth_m"]["T-Z1"],
                     tower=float(by_id["T-Z1"]["tower_h"]),
                     active_daily=True),
        "T-RE": dict(cap=float(by_id["T-RE"]["m3"]), init=0.80 * float(by_id["T-RE"]["m3"]),
                     elev=float(by_id["T-RE"]["elev"]),
                     depth=ASSUMPTIONS["tank_depth_m"]["T-RE"],
                     active_daily=False),
        "T-E1": dict(cap=float(by_id["T-E1"]["m3"]), init=0.80 * float(by_id["T-E1"]["m3"]),
                     elev=float(by_id["T-E1"]["elev"]),
                     depth=ASSUMPTIONS["tank_depth_m"]["T-E1"],
                     tower=float(by_id["T-E1"]["tower_h"]),
                     active_daily=False),
    }
    # 2% sediment dead storage on every tank; single system fire reserve (108 m3) held once at PLANT clearwell
    for k, t in tanks.items():
        t["dead"] = ASSUMPTIONS["dead_storage_frac"] * t["cap"]
    tanks["PLANT"]["dead"] += FIRE_M3
    return tanks


TANKS = _build_tanks()

Z1_FEEDERS = ["FEED-01", "FEED-02", "FEED-03"]
RN_FEEDERS = ["FEED-05", "FEED-06", "FEED-11"]
RH_FEEDERS = ["FEED-04", "FEED-07", "FEED-08", "FEED-09", "FEED-10"]


class Replication(object):
    def __init__(self, seed=1, hours=8760, warmup=720, break_scale=1.0,
                 pop_scale=1.0, lost_pump_group=None, lost_duty_group=None,
                 feed01_on_rh=False,
                 record_trace=False, trace_hours=200, disable=(),
                 plant_outage_hours=None, agent_layer=None,
                 dispatch_policy="fcfs", control_policy="hysteresis"):
        self.seed = seed
        # Independent deterministic RNG streams per stochastic process (Defect #1)
        self.rng = _stream_rng(seed, "demand")
        self.rng_plant = _stream_rng(seed, "plant")
        self.rng_pumps = {
            (g, i): _stream_rng(seed, f"pump:{g}:{i}")
            for g, spec in PUMP_GROUPS.items()
            for i in range(spec["units"])
        }
        self.rng_pipes = {
            seg["id"]: _stream_rng(seed, f"pipe:{seg['id']}")
            for seg in ALL_SEGS
        }
        self.hours = hours
        self.warmup = warmup
        self.break_scale = break_scale
        self.pop_scale = pop_scale
        self.lost_pump_group = lost_pump_group
        self.lost_duty_group = lost_duty_group
        self.feed01_on_rh = feed01_on_rh
        self.env = simpy.Environment()
        self.disable = set(disable)
        self.plant_outage_hours = plant_outage_hours
        self.record_trace = record_trace
        self.trace_hours = trace_hours
        self.agent_layer = agent_layer
        self.dispatch_policy = dispatch_policy
        self.control_policy = control_policy
        self._build()

    def _dispatch_priority(self, asset_id):
        meta = ASSET_DISPATCH_META.get(asset_id, dict(dist_km=2.0, pop=0, tier=2))
        if self.dispatch_policy == "priority":
            return (meta["tier"], -meta["pop"])
        if self.dispatch_policy == "nearest":
            return (round(meta["dist_km"], 3), meta["tier"])
        if self.dispatch_policy == "severity":
            return (-meta["pop"], meta["tier"])
        return 0  # fcfs

    def _travel_time_h(self, asset_id):
        if self.dispatch_policy == "fcfs" and self.agent_layer is None:
            return 0.0  # preserve exact baseline timing when default fcfs + no agents
        meta = ASSET_DISPATCH_META.get(asset_id, dict(dist_km=2.0, pop=0, tier=2))
        return ASSUMPTIONS["crew_dispatch_setup_h"] + meta["dist_km"] / ASSUMPTIONS["crew_travel_speed_kmh"]

    def _build(self):
        env = self.env
        self.tanks = {k: simpy.Container(env, capacity=t["cap"], init=t["init"])
                      for k, t in TANKS.items()}
        self.crews = simpy.PriorityResource(env, capacity=ASSUMPTIONS["n_repair_crews"])
        self.units = {}
        for g, spec in PUMP_GROUPS.items():
            n = spec["units"]
            if self.lost_duty_group == g:
                # Remove standby + 1 duty unit so capacity genuinely drops below q_duty (Defect #15)
                n = max(1, spec["duty"] - 1)
            elif self.lost_pump_group == g:
                n = max(1, n - 1)
            self.units[g] = [True] * n
        self.pipe_ok = {s["id"]: True for s in ALL_SEGS}
        self.plant_up = True

        # Generate hourly demand directly for each of the 63 real areas
        prof = PROFILE
        ndays = (self.hours + self.warmup) // 24 + 2
        lo, hi = ASSUMPTIONS["day_factor_clip"]
        sd = ASSUMPTIONS["day_factor_sd"]
        dayf = [min(hi, max(lo, self.rng.gauss(1.0, sd))) for _ in range(ndays)]
        sig = ASSUMPTIONS["hour_noise_sigma"]
        mu = -0.5 * sig * sig
        # Feeder-level hourly noise preserves exact statistical variance across the 11 feeders
        feeder_noise = {
            fid: [math.exp(self.rng.gauss(mu, sig)) for _ in range(self.hours + self.warmup)]
            for fid in FEEDER_SPECS
        }
        self.demand = {}
        for area_id, area in AREAS.items():
            base = area["q_avg"] * self.pop_scale
            if base <= 0.0:
                self.demand[area_id] = [0.0] * (self.hours + self.warmup)
            else:
                fn = feeder_noise[area["feeder"]]
                self.demand[area_id] = [
                    base * prof[h % 24] * dayf[h // 24] * fn[h]
                    for h in range(self.hours + self.warmup)
                ]

        z = 1.645
        if self.control_policy == "legacy":
            deadband_min_frac = 0.10
            close_frac = 0.98
        elif self.control_policy == "demand_aware":
            deadband_min_frac = 0.28
            close_frac = 0.98
        else:
            deadband_min_frac = ASSUMPTIONS["valve_deadband_min_frac"]
            close_frac = ASSUMPTIONS["valve_close_frac"]
        design_R = design_reorder_m3()
        self.qr = {}
        for key, feeders, tank, pump, src in (
                ("RN", RN_FEEDERS, "T-RN", "P-02", "M500"),
                ("RH", RH_FEEDERS, "T-RH", "P-03", "H900"),
                ("Z1", Z1_FEEDERS, "T-Z1", "P-05", "P-05")):
            L = (ASSUMPTIONS["break_repair_mean_h"] if src != "P-05"
                 else ASSUMPTIONS["pump_mttr_h"])
            dbar = sum(AREAS[aid]["q_avg"] for fid in feeders for aid in FEEDER_AREAS[fid]) * self.pop_scale
            m3h = dbar * 3.6
            sd_d = ASSUMPTIONS["day_factor_sd"] * m3h
            Le = L + 1.0
            R = TANKS[tank]["dead"] + m3h * Le + z * sd_d * math.sqrt(Le)
            cap = TANKS[tank]["cap"]
            max_R_for_deadband = (close_frac - deadband_min_frac) * cap
            R_op = max(min(R, max_R_for_deadband), TANKS[tank]["dead"] + 0.02 * cap)
            if key == "Z1" and design_R is not None:
                R_op = min(design_R, max_R_for_deadband)
            self.qr[key] = dict(dbar=dbar, L_h=L, L_eff_h=L + 1.0, R_reliability=R, R_op=R_op,
                                cap=cap, tank=tank, pump=pump, q_refill=close_frac * cap - R_op,
                                source=src)

        n_blocks = max(1, math.ceil(self.hours / 720.0))
        self.m = dict(
            shortage_hours=0, shortage_m3=0.0,
            area_short_hours={k: 0 for k in AREAS},
            area_short_m3={k: 0.0 for k in AREAS},
            area_pressure_hours={k: 0 for k in AREAS},
            area_short_events={k: 0 for k in AREAS},
            area_min_pressure={k: 99.0 for k in AREAS},
            area_min_operating_pressure={k: 99.0 for k in AREAS},
            area_depressurized_hours={k: 0 for k in AREAS},
            feeder_short_hours={k: 0 for k in FEEDER_SPECS},
            feeder_short_m3={k: 0.0 for k in FEEDER_SPECS},
            feeder_pressure_hours={k: 0 for k in FEEDER_SPECS},
            feeder_short_events={k: 0 for k in FEEDER_SPECS},
            feeder_min_pressure={k: 99.0 for k in FEEDER_SPECS},
            feeder_min_operating_pressure={k: 99.0 for k in FEEDER_SPECS},
            feeder_depressurized_hours={k: 0 for k in FEEDER_SPECS},
            district_short_hours={str(d["id"]): 0 for d in DISTRICTS},
            district_short_m3={str(d["id"]): 0.0 for d in DISTRICTS},
            district_pressure_hours={str(d["id"]): 0 for d in DISTRICTS},
            district_min_pressure={str(d["id"]): 99.0 for d in DISTRICTS},
            district_min_operating_pressure={str(d["id"]): 99.0 for d in DISTRICTS},
            district_depressurized_hours={str(d["id"]): 0 for d in DISTRICTS},
            tank_min={k: TANKS[k]["cap"] for k in TANKS},
            tank_hours_below_dead={k: 0 for k in TANKS},
            areas_in_shortage_hist=[0] * (len(AREAS) + 1),
            feeders_in_shortage_hist=[0] * (len(FEEDER_SPECS) + 1),
            hours_counted=0, hours_total=0,
            # Strictly counted-period accumulators (Defect #2, #3, #11)
            breaks=0, break_hours=0.0, pump_out_hours=0.0, plant_out_hours=0.0,
            breaks_counted=0, break_hours_counted=0.0,
            pump_out_hours_counted=0.0, plant_out_hours_counted=0.0,
            pump_failures_counted=0,
            zone_empty_hours={"Z1": 0, "RN": 0, "RH": 0},
            pump_start_events={"RN": 0, "RH": 0, "Z1": 0},
            pump_start_levels={"RN": [], "RH": [], "Z1": []},
            cycle_times={"RN": [], "RH": [], "Z1": []},
            drawdown_times={"RN": [], "RH": [], "Z1": []},
            group_unavail_hours={g: 0 for g in PUMP_GROUPS},
            main_unavail_hours={s["id"]: 0 for s in ALL_SEGS},
            supply_m3=0.0, demand_m3=0.0, prod_m3=0.0,
            cap_bound_hours={"RN": 0, "RH": 0, "Z1": 0},
            stockout_cycles={"RN": 0, "RH": 0, "Z1": 0},
            cycles={"RN": 0, "RH": 0, "Z1": 0},
            pump_group_cycles={g: 0 for g in PUMP_GROUPS},
            prv_discrete_cycles={p["id"]: 0 for p in D["prvs"]},
            block_short=[0.0] * n_blocks, block_level=[0.0] * n_blocks,
            block_demand=[0.0] * n_blocks, block_hours=[0] * n_blocks,
            storage_start=None, storage_end=0.0,
            agent_tanker_delivered_m3=0.0,
            agent_hh_buffered_m3=0.0,
            agent_hh_refill_m3=0.0,
            repair_wait_hours=[],
            repair_response_hours=[],
            repair_service_hours=[],
            pipe_repair_service_hours=[],
            pump_repair_service_hours=[],
            max_queue_len=0,
            crew_busy_hours=0.0,
            unresolved_failures=0,
            pump_energy_kwh=0.0,
            pump_run_hours={g: 0 for g in PUMP_GROUPS},
        )
        self.state = {key: dict(inlet_open=False, last_start=None, last_close=None,
                                hit_dead=False) for key in self.qr}
        self._pump_running = {g: False for g in PUMP_GROUPS}
        self._pump_last_change = {g: -999.0 for g in PUMP_GROUPS}
        self.trace = []
        self._prev_short_area = {k: False for k in AREAS}
        self._prev_short_feeder = {k: False for k in FEEDER_SPECS}

    # ---------------- failure processes ----------------
    def pump_failures(self, g):
        for i in range(len(self.units[g])):
            self.env.process(self._unit_failures(g, i))

    def _unit_failures(self, g, i):
        env = self.env
        rng = self.rng_pumps[(g, i)]
        while True:
            yield env.timeout(rng.expovariate(1.0 / ASSUMPTIONS["pump_mttf_h"]))
            if not self.units[g][i]:
                continue
            self.units[g][i] = False
            t0 = env.now
            prio = self._dispatch_priority(g)
            with self.crews.request(priority=prio) as req:
                if len(self.crews.queue) > self.m["max_queue_len"]:
                    self.m["max_queue_len"] = len(self.crews.queue)
                yield req
                wait_h = max(0.0, env.now - t0)
                travel_h = self._travel_time_h(g)
                repair_h = rng.expovariate(1.0 / ASSUMPTIONS["pump_mttr_h"])
                if self.agent_layer is not None:
                    repair_h = self.agent_layer.adjust_repair_time(g, repair_h)
                yield env.timeout(travel_h + repair_h)
            self.units[g][i] = True
            if self.warmup <= t0 < self.warmup + self.hours:
                self.m["pump_failures_counted"] += 1
                self.m["repair_wait_hours"].append(wait_h)
                self.m["repair_response_hours"].append(wait_h + travel_h)
                self.m["repair_service_hours"].append(repair_h)
                self.m["pump_repair_service_hours"].append(repair_h)
                self.m["crew_busy_hours"] += travel_h + repair_h
            overlap = max(0.0, min(env.now, self.warmup + self.hours) - max(t0, self.warmup))
            if overlap > 0:
                self.m["pump_out_hours_counted"] += overlap
                self.m["pump_out_hours"] += overlap

    def plant_outages(self):
        env = self.env
        rng = self.rng_plant
        while True:
            yield env.timeout(rng.expovariate(1.0 / ASSUMPTIONS["plant_mtbf_h"]))
            self.plant_up = False
            t0 = env.now
            if self.plant_outage_hours:
                lo, hi = self.plant_outage_hours
                yield env.timeout(rng.uniform(lo, hi))
            else:
                yield env.timeout(rng.expovariate(1.0 / ASSUMPTIONS["plant_mttr_h"]))
            self.plant_up = True
            overlap = max(0.0, min(env.now, self.warmup + self.hours) - max(t0, self.warmup))
            if overlap > 0:
                self.m["plant_out_hours_counted"] += overlap
                self.m["plant_out_hours"] += overlap

    def pipe_breaks(self, seg):
        env = self.env
        rng = self.rng_pipes[seg["id"]]
        lam = seg_break_rate(seg, self.break_scale)
        if lam <= 0:
            return
        while True:
            yield env.timeout(rng.expovariate(lam))
            if not self.pipe_ok[seg["id"]]:
                continue
            self.pipe_ok[seg["id"]] = False
            t0 = env.now
            prio = self._dispatch_priority(seg["id"])
            with self.crews.request(priority=prio) as req:
                if len(self.crews.queue) > self.m["max_queue_len"]:
                    self.m["max_queue_len"] = len(self.crews.queue)
                yield req
                wait_h = max(0.0, env.now - t0)
                travel_h = self._travel_time_h(seg["id"])
                repair_h = rng.expovariate(1.0 / ASSUMPTIONS["break_repair_mean_h"])
                if self.agent_layer is not None:
                    repair_h = self.agent_layer.adjust_repair_time(seg["id"], repair_h)
                yield env.timeout(travel_h + repair_h)
            self.pipe_ok[seg["id"]] = True
            if self.warmup <= t0 < self.warmup + self.hours:
                self.m["breaks_counted"] += 1
                self.m["breaks"] += 1
                self.m["repair_wait_hours"].append(wait_h)
                self.m["repair_response_hours"].append(wait_h + travel_h)
                self.m["repair_service_hours"].append(repair_h)
                self.m["pipe_repair_service_hours"].append(repair_h)
                self.m["crew_busy_hours"] += travel_h + repair_h
            overlap = max(0.0, min(env.now, self.warmup + self.hours) - max(t0, self.warmup))
            if overlap > 0:
                self.m["break_hours_counted"] += overlap
                self.m["break_hours"] += overlap

    # ---------------- helpers ----------------
    def group_capacity(self, g):
        spec = PUMP_GROUPS[g]
        up = sum(1 for u in self.units[g] if u)
        return min(up, spec["duty"]) * spec["q"]

    def group_head(self, g, q):
        spec = PUMP_GROUPS[g]
        if q <= 0:
            return spec["head"]
        return max(0.0, spec["h0"] - spec["a"] * q * q)

    def trunk_caps(self):
        if not self.pipe_ok["MAN-01"]:
            return 0.0, 0.0, 0.0
        t1 = sum(_capacity_ls(TRUNK_DN[s]) for s in ("T1-A", "T1-B") if self.pipe_ok[s])
        m5 = _capacity_ls(TRUNK_DN["M500"]) if self.pipe_ok["M500"] else 0.0
        h9 = _capacity_ls(TRUNK_DN["H900"]) if self.pipe_ok["H900"] else 0.0
        return t1, m5, h9

    def _adjust(self, tank, delta):
        c = self.tanks[tank]
        if delta > 1e-9:
            amt = min(delta, c.capacity - c.level)
            if amt > 1e-9:
                c.put(amt)
        elif delta < -1e-9:
            amt = min(-delta, max(0.0, c.level - TANKS[tank]["dead"]))
            if amt > 1e-9:
                c.get(amt)

    # ---------------- one hour ----------------
    def step(self, h):
        env = self.env
        t = env.now
        counted = h >= self.warmup

        # Raw area demands (with optional agent-layer post-outage household refill surge)
        base_dem_area = {aid: v[h] for aid, v in self.demand.items()}
        if self.agent_layer is not None:
            dem_area, refill_m3 = self.agent_layer.apply_refill_demand(base_dem_area)
            if counted:
                self.m["agent_hh_refill_m3"] += refill_m3
        else:
            dem_area = base_dem_area

        dem_feeder = {
            fid: sum(dem_area[aid] for aid in FEEDER_AREAS[fid])
            for fid in FEEDER_SPECS
        }
        isolated = {seg["feeder"]: (not self.pipe_ok[seg["id"]]) for seg in FEEDERS}

        z1 = ["FEED-02", "FEED-03"] if self.feed01_on_rh else Z1_FEEDERS
        rh = RH_FEEDERS + (["FEED-01"] if self.feed01_on_rh else [])
        d_z1 = sum(dem_feeder[x] for x in z1)
        d_rn = sum(dem_feeder[x] for x in RN_FEEDERS)
        d_rh = sum(dem_feeder[x] for x in rh)
        lvl = {k: self.tanks[k].level for k in TANKS}
        if counted and self.m["storage_start"] is None:
            self.m["storage_start"] = sum(lvl.values())

        # ---- trunk and plant -------------------------------------------
        t1_cap, m5_cap, h9_cap = self.trunk_caps()
        d_z1_mean = self.qr["Z1"]["dbar"]
        tz1_avail = max(0.0, lvl["T-Z1"] - TANKS["T-Z1"]["dead"]) / 3.6
        tz1_peak_shave = (
            0.0 if self.control_policy == "legacy"
            else max(0.0, min(d_z1 - d_z1_mean, ASSUMPTIONS["tz1_outlet_ls"], tz1_avail))
        )
        p05_open = self.state["Z1"]["inlet_open"] and (tz1_peak_shave <= 1e-6)
        p05_cap = self.group_capacity("P-05")
        p05_req = min(p05_cap,
                      max(0.0, TANKS["T-Z1"]["cap"] - lvl["T-Z1"]) / 3.6) if p05_open else 0.0
        zone1_t1_target = max(0.0, d_z1 - tz1_peak_shave)
        zone1_need = zone1_t1_target + p05_req

        prod = float(P["plant_ls"]) if self.plant_up else 0.0
        p01_cap = self.group_capacity("P-01")
        avail = min(p01_cap, max(0.0, lvl["PLANT"] - TANKS["PLANT"]["dead"]) / 3.6)
        f_t1 = min(zone1_need, t1_cap, avail)
        rem = max(0.0, avail - f_t1)
        m5_req = min(m5_cap, d_rn + max(0.0, TANKS["T-RN"]["cap"] - lvl["T-RN"]) / 3.6) \
            if self.state["RN"]["inlet_open"] else 0.0
        h9_req = min(h9_cap, d_rh + max(0.0, TANKS["T-RH"]["cap"] - lvl["T-RH"]) / 3.6) \
            if self.state["RH"]["inlet_open"] else 0.0
        req_tot = m5_req + h9_req
        if req_tot > 0:
            share = min(1.0, rem / req_tot)
            f_m5, f_h9 = m5_req * share, h9_req * share
        else:
            f_m5 = f_h9 = 0.0
        outlet_q = f_t1 + f_m5 + f_h9
        drop_plant = max(0.0, PUMP_GROUPS["P-01"]["head"] -
                         self.group_head("P-01", outlet_q))
        prod_in = min(prod, max(0.0, TANKS["PLANT"]["cap"] - lvl["PLANT"]) / 3.6)
        self._adjust("PLANT", (prod_in - outlet_q) * 3.6)

        # ---- zone 1: T1 direct + T-Z1 ----------------------------------
        p05_fill = min(p05_req, f_t1)
        direct = f_t1 - p05_fill
        if p05_fill > 0:
            self._adjust("T-Z1", p05_fill * 3.6)
        tz1_out = max(0.0, min(d_z1 - direct, ASSUMPTIONS["tz1_outlet_ls"], tz1_avail))
        if tz1_out > 0:
            self._adjust("T-Z1", -tz1_out * 3.6)
        sup_z1 = min(d_z1, direct + tz1_out)
        # Elevated tower T-Z1: tank floor sits at (elev + tower - depth = 132 m), water surface is 132..136 m (Defect #39)
        tz1_base = TANKS["T-Z1"]["elev"] + TANKS["T-Z1"]["tower"] - TANKS["T-Z1"]["depth"]
        surface_tz1 = tz1_base + TANKS["T-Z1"]["depth"] * (lvl["T-Z1"] / TANKS["T-Z1"]["cap"])
        hgl_t1 = min(HGL_Z1, ASSUMPTIONS["plant_outlet_hgl"] - drop_plant) if direct > 0.01 else 0.0
        hgl_tz1 = min(HGL_Z1, surface_tz1 - 1.0) if tz1_out > 0.01 else 0.0
        hgl_z1 = max(hgl_t1, hgl_tz1)

        # ---- zones 2 and 3 ---------------------------------------------
        zone_out = {}
        for key, feeders, tank, pump, nominal, inflow in (
                ("RN", RN_FEEDERS, "T-RN", "P-02", HGL_Z2, f_m5),
                ("RH", rh, "T-RH", "P-03", HGL_Z3, f_h9)):
            spec = PUMP_GROUPS[pump]
            dem_g = sum(dem_feeder[x] for x in feeders)
            cap_g = self.group_capacity(pump)
            qmax = spec["q_max"] * (cap_g / spec["q_duty"]) if cap_g > 0 else 0.0
            avail_w = max(0.0, lvl[tank] - TANKS[tank]["dead"]) / 3.6 + inflow
            delivered = max(0.0, min(dem_g, qmax, avail_w))
            if counted and dem_g > qmax + 1e-6:
                self.m["cap_bound_hours"][key] += 1
            self._adjust(tank, (inflow - delivered) * 3.6)
            if delivered <= 1e-9:
                hgl = 0.0
            else:
                hgl = min(nominal, nominal + self.group_head(pump, delivered) - spec["head"])
            zone_out[key] = (feeders, dem_g, delivered, hgl)
        _, rn_dem, rn_del, hgl_rn = zone_out["RN"]
        _, rh_dem, rh_del, hgl_rh = zone_out["RH"]

        p04_cap = self.group_capacity("P-04")

        # ---- serve per physical feeder ---------------------------------
        served_feeder = {}
        for fid in FEEDER_SPECS:
            d = dem_feeder[fid]
            if isolated.get(fid):
                served_feeder[fid] = 0.0
                continue
            if fid in z1:
                frac = sup_z1 / d_z1 if d_z1 > 0 else 0.0
                served_feeder[fid] = d * frac
            elif fid in RN_FEEDERS:
                frac = rn_del / rn_dem if rn_dem > 0 else 0.0
                served_feeder[fid] = d * frac
                if fid == "FEED-11":
                    served_feeder[fid] = min(served_feeder[fid], p04_cap)
            else:
                frac = rh_del / rh_dem if rh_dem > 0 else 0.0
                served_feeder[fid] = d * frac
            served_feeder[fid] = min(served_feeder[fid], d)

        hgl_feeder = {}
        for fid in z1:
            hgl_feeder[fid] = hgl_z1
        for fid in RN_FEEDERS:
            hgl_feeder[fid] = hgl_rn
        if p04_cap > 0 and served_feeder.get("FEED-11", 0.0) > 0:
            hgl_feeder["FEED-11"] = min(HGL_Z3, HGL_Z3 +
                                        self.group_head("P-04", served_feeder["FEED-11"]) -
                                        PUMP_GROUPS["P-04"]["head"])
        elif p04_cap <= 0:
            hgl_feeder["FEED-11"] = 0.0
        for fid in rh:
            hgl_feeder[fid] = hgl_rh
        for fid in FEEDER_SPECS:
            if isolated.get(fid):
                hgl_feeder[fid] = 0.0

        # ---- score per real area (63 areas) & per feeder ---------------
        feeder_hf = {}
        for fid, fspec in FEEDER_SPECS.items():
            q = max(served_feeder[fid], 1e-9)
            feeder_hf[fid] = fspec["hf"] * (q / fspec["q_peak_ls"]) ** 1.852 if fspec["q_peak_ls"] > 0 else 0.0

        short_any = False
        n_areas_short = 0
        n_feeders_short = 0
        tot_d = tot_s = 0.0

        # Elevation-aware hydraulic allocation per real area (Defect #4):
        # When a feeder is supply-constrained, lower-elevation areas receive water first under
        # gravity/head priority while highest elev_max areas lose flow/pressure first; mass balance exact.
        served_area = {}
        unmet_area = {}
        for fid, aids in FEEDER_AREAS.items():
            rem_q = served_feeder[fid]
            ordered = sorted(aids, key=lambda aid: (AREAS[aid]["elev_max"], aid))
            for aid in ordered:
                d_a = dem_area[aid]
                if d_a <= 1e-12 or rem_q <= 1e-12:
                    s_a = 0.0
                elif rem_q >= d_a:
                    s_a = d_a
                else:
                    s_a = rem_q
                rem_q = max(0.0, rem_q - s_a)
                served_area[aid] = s_a
                unmet_area[aid] = max(0.0, d_a - s_a)

        # Optional Phase 10 agent layer: household storage buffer + water tanker relief
        if self.agent_layer is not None:
            eff_unmet, hh_buf_m3, tanker_m3 = self.agent_layer.mitigate_shortage(
                dem_area, served_area, unmet_area
            )
            if counted:
                self.m["agent_hh_buffered_m3"] += hh_buf_m3
                self.m["agent_tanker_delivered_m3"] += tanker_m3
        else:
            eff_unmet = unmet_area

        for aid, area in AREAS.items():
            fid = area["feeder"]
            d_a = dem_area[aid]
            s_a = served_area[aid]
            u_a = eff_unmet[aid]
            tot_d += d_a
            tot_s += s_a
            hgl = hgl_feeder[fid]
            hf = feeder_hf[fid]
            if hgl > 0 and (s_a > 1e-9 or d_a <= 1e-9):
                p_worst = max(0.0, (hgl - hf - area["elev_max"]) / M_PER_BAR - 1.0)
                depress = (p_worst <= 1e-9)
            else:
                p_worst = 0.0
                depress = True
            is_short = (u_a > 0.01 * d_a) and d_a > 0.01
            if counted:
                if is_short:
                    self.m["area_short_hours"][aid] += 1
                    self.m["area_short_m3"][aid] += u_a * 3.6
                    self.m["shortage_m3"] += u_a * 3.6
                    if not self._prev_short_area[aid]:
                        self.m["area_short_events"][aid] += 1
                if p_worst < 1.5:
                    self.m["area_pressure_hours"][aid] += 1
                if depress:
                    self.m["area_depressurized_hours"][aid] += 1
                elif p_worst < self.m["area_min_operating_pressure"][aid]:
                    self.m["area_min_operating_pressure"][aid] = p_worst
                if p_worst < self.m["area_min_pressure"][aid]:
                    self.m["area_min_pressure"][aid] = p_worst
                # Sync 50 linked design districts for downstream web compatibility
                did = area.get("design_district_id")
                if did is not None:
                    sid = str(did)
                    if is_short:
                        self.m["district_short_hours"][sid] += 1
                        self.m["district_short_m3"][sid] += u_a * 3.6
                    if p_worst < 1.5:
                        self.m["district_pressure_hours"][sid] += 1
                    if depress:
                        self.m["district_depressurized_hours"][sid] += 1
                    elif p_worst < self.m["district_min_operating_pressure"][sid]:
                        self.m["district_min_operating_pressure"][sid] = p_worst
                    if p_worst < self.m["district_min_pressure"][sid]:
                        self.m["district_min_pressure"][sid] = p_worst
            self._prev_short_area[aid] = is_short
            if is_short:
                short_any = True
                n_areas_short += 1

        # Feeder-level rollups (11 physical feeders)
        for fid, fspec in FEEDER_SPECS.items():
            aids = FEEDER_AREAS[fid]
            d_f = dem_feeder[fid]
            u_f = sum(eff_unmet[aid] for aid in aids)
            emax_f = max((AREAS[aid]["elev_max"] for aid in aids), default=90.0)
            hgl = hgl_feeder[fid]
            hf = feeder_hf[fid]
            if hgl > 0 and served_feeder[fid] > 1e-9:
                p_f = max(0.0, (hgl - hf - emax_f) / M_PER_BAR - 1.0)
                dep_f = (p_f <= 1e-9)
            else:
                p_f = 0.0
                dep_f = True
            is_short_f = (u_f > 0.01 * d_f) and d_f > 0.1
            if counted:
                if is_short_f:
                    self.m["feeder_short_hours"][fid] += 1
                    self.m["feeder_short_m3"][fid] += u_f * 3.6
                    if not self._prev_short_feeder[fid]:
                        self.m["feeder_short_events"][fid] += 1
                if p_f < 1.5:
                    self.m["feeder_pressure_hours"][fid] += 1
                if dep_f:
                    self.m["feeder_depressurized_hours"][fid] += 1
                elif p_f < self.m["feeder_min_operating_pressure"][fid]:
                    self.m["feeder_min_operating_pressure"][fid] = p_f
                if p_f < self.m["feeder_min_pressure"][fid]:
                    self.m["feeder_min_pressure"][fid] = p_f
            self._prev_short_feeder[fid] = is_short_f
            if is_short_f:
                n_feeders_short += 1

        # Record trace from h=0 so warm-up transients are genuinely captured (Defect #6)
        if self.record_trace and h < self.trace_hours:
            self.trace.append(dict(
                h=h, short=n_areas_short, short_feeders=n_feeders_short,
                level={k: self.tanks[k].level for k in TANKS},
                hgl={"z1": hgl_z1, "rn": hgl_rn, "rh": hgl_rh},
                demand=tot_d, served=tot_s, plant_up=self.plant_up,
                pumps={g: self.group_capacity(g) for g in PUMP_GROUPS}))

        if counted:
            blk = (h - self.warmup) // 720
            if blk < len(self.m["block_hours"]):
                self.m["block_short"][blk] += (1 if short_any else 0)
                self.m["block_level"][blk] += sum(self.tanks[k].level for k in TANKS)
                self.m["block_demand"][blk] += tot_d * 3.6
                self.m["block_hours"][blk] += 1
            self.m["hours_counted"] += 1
            self.m["demand_m3"] += tot_d * 3.6
            self.m["supply_m3"] += tot_s * 3.6
            self.m["prod_m3"] += prod_in * 3.6
            self.m["storage_end"] = sum(self.tanks[k].level for k in TANKS)
            if short_any:
                self.m["shortage_hours"] += 1
            self.m["areas_in_shortage_hist"][n_areas_short] += 1
            self.m["feeders_in_shortage_hist"][n_feeders_short] += 1
            for k in TANKS:
                lv = self.tanks[k].level
                if lv < self.m["tank_min"][k]:
                    self.m["tank_min"][k] = lv
                if lv <= TANKS[k]["dead"] + 1e-6:
                    self.m["tank_hours_below_dead"][k] += 1
            for key, tank in (("Z1", "T-Z1"), ("RN", "T-RN"), ("RH", "T-RH")):
                if self.tanks[tank].level <= TANKS[tank]["dead"] + 1e-6:
                    self.m["zone_empty_hours"][key] += 1
            for g in PUMP_GROUPS:
                if self.group_capacity(g) < PUMP_GROUPS[g]["q_duty"] - 1e-9:
                    self.m["group_unavail_hours"][g] += 1
            for seg in ALL_SEGS:
                if not self.pipe_ok[seg["id"]]:
                    self.m["main_unavail_hours"][seg["id"]] += 1
            self.m["hours_total"] += 1

        # Track pump group on/off transitions (P-01..P-05)
        pump_flows = {
            "P-01": outlet_q,
            "P-02": rn_del,
            "P-03": rh_del,
            "P-04": served_feeder.get("FEED-11", 0.0),
            "P-05": p05_fill,
        }
        for g, q_flow in pump_flows.items():
            now_on = q_flow > 1e-6
            if counted and now_on:
                self.m["pump_run_hours"][g] += 1
                # Hydraulic wire-to-water energy: rho*g*Q(m3/s)*H(m) / (1000 * eta=0.75) kWh
                head_m = self.group_head(g, q_flow)
                self.m["pump_energy_kwh"] += (9.81 * (q_flow / 1000.0) * head_m) / 0.75
            if now_on and not self._pump_running[g]:
                if counted:
                    self.m["pump_group_cycles"][g] += 1
                self._pump_last_change[g] = t
            elif not now_on and self._pump_running[g]:
                self._pump_last_change[g] = t
            self._pump_running[g] = now_on

        # ---- (Q,R) inlet control with policy-specific hysteresis & dwell ----
        if self.control_policy == "legacy":
            min_open_h = 0.0
            min_close_h = 0.0
        else:
            min_open_h = ASSUMPTIONS["valve_min_open_h"]
            min_close_h = ASSUMPTIONS["valve_min_close_h"]
        close_frac = ASSUMPTIONS["valve_close_frac"]
        off_peak_night = (self.control_policy == "demand_aware") and (PROFILE[h % 24] < 0.70)
        for key, q in self.qr.items():
            st = self.state[key]
            lv = self.tanks[q["tank"]].level
            dead = TANKS[q["tank"]]["dead"]
            if lv <= dead + 1e-6:
                st["hit_dead"] = True
            req_open_h = max(min_open_h, ASSUMPTIONS["pump_min_run_h"]) if (key == "Z1" and self.control_policy != "legacy") else min_open_h
            req_close_h = max(min_close_h, ASSUMPTIONS["pump_min_stop_h"]) if (key == "Z1" and self.control_policy != "legacy") else min_close_h
            since_close = (t - st["last_close"]) if st["last_close"] is not None else 1e9
            since_open = (t - st["last_start"]) if st["last_start"] is not None else 1e9
            emergency_low = lv <= dead + 0.10 * q["cap"]
            eff_R = min(0.88 * q["cap"], q["R_op"] + 0.08 * q["cap"]) if off_peak_night else q["R_op"]
            if not st["inlet_open"] and lv <= eff_R and (since_close >= req_close_h or emergency_low):
                st["inlet_open"] = True
                st["last_start"] = t
                if st["last_close"] is not None:
                    # Drawdown time = closed interval only (Defect #9)
                    self.m["drawdown_times"][key].append(t - st["last_close"])
                    if counted:
                        self.m["cycles"][key] += 1
                        if st["hit_dead"]:
                            self.m["stockout_cycles"][key] += 1
                st["hit_dead"] = False
                if counted:
                    self.m["pump_start_events"][key] += 1
                    self.m["pump_start_levels"][key].append(lv)
            elif st["inlet_open"] and (
                (lv >= close_frac * q["cap"] and since_open >= req_open_h)
                or lv >= 0.995 * q["cap"]
            ):
                st["inlet_open"] = False
                if st["last_close"] is not None:
                    # Cycle time = full closed + open interval (Defect #9)
                    self.m["cycle_times"][key].append(t - st["last_close"])
                st["last_close"] = t

    def run(self):
        env = self.env
        if "pumps" not in self.disable:
            for g in PUMP_GROUPS:
                self.pump_failures(g)
        if "plant" not in self.disable:
            env.process(self.plant_outages())
        if "breaks" not in self.disable:
            for seg in ALL_SEGS:
                env.process(self.pipe_breaks(seg))
        env.process(self._loop())
        env.run(until=self.hours + self.warmup + 1)
        self.m["unresolved_failures"] = sum(1 for ok in self.pipe_ok.values() if not ok) + sum(
            1 for units in self.units.values() for ok in units if not ok
        )
        return self.m

    def _loop(self):
        for h in range(self.hours + self.warmup):
            self.step(h)
            yield self.env.timeout(1)


def run_rep(seed, **kw):
    r = Replication(seed=seed, **kw)
    m = r.run()
    m["seed"] = seed
    m["qr"] = r.qr
    m["trace"] = r.trace
    m["run_metadata"] = dict(
        model_version=MODEL_VERSION,
        design_version=str(P.get("version", "v27")),
        seed=seed,
        hours=r.hours,
        warmup=r.warmup,
        pop_scale=r.pop_scale,
        break_scale=r.break_scale,
        lost_pump_group=r.lost_pump_group,
        feed01_on_rh=r.feed01_on_rh,
        disable=sorted(r.disable),
        agent_layer=bool(r.agent_layer is not None),
        dispatch_policy=r.dispatch_policy,
        control_policy=r.control_policy,
    )
    return m


if __name__ == "__main__":
    import time
    t0 = time.time()
    m = run_rep(1, record_trace=True)
    print("elapsed %.2fs" % (time.time() - t0))
    print("areas:", len(AREAS), "total pop:", sum(a["pop"] for a in AREAS.values()),
          "mean demand L/s:", round(sum(a["q_avg"] for a in AREAS.values()), 2))
    print("shortage hours", m["shortage_hours"], "of", m["hours_counted"])
    print("shortage m3", round(m["shortage_m3"], 1))
    print("breaks", m["breaks"], "plant outage h", round(m["plant_out_hours"], 1))
    print("tank min", {k: round(v) for k, v in m["tank_min"].items()})
    print("feeder short hours", m["feeder_short_hours"])
    print("cycles", m["cycles"], "pump_group_cycles", m["pump_group_cycles"])
