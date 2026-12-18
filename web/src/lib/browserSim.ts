import { assetUrl } from './baseUrl.ts';
import type { CustomSimulationRun, SimulationInputParams } from '../store/useView';
import type { DesignData, ResultsData, TimeseriesData } from '../data/types';

/**
 * In-Browser TypeScript Simulation Port of `simulation/model.py` + `simulation/agents.py`.
 *
 * Parameter-aligned with `design/design_v27-final.json` and `simulation/model.py` ASSUMPTIONS:
 * - Diurnal profile & peak factor kph=1.8 (Defect #23)
 * - Max pipe velocity v_max_ms=1.5 from design criteria (Defect #24)
 * - Real tank IDs T-G1, T-G2, T-RN, T-RH, T-Z1, T-RE with design elev & tower_h (Defect #25)
 * - Per-material pipe break rates: 0.095 DI / 0.007 PE per km/yr (Defect #26)
 * - Plant MTBF 1,500 h / MTTR 5 h & pump MTTF 4,000 h / MTTR 8 h (Defect #27)
 * - Warm-up 720 h & T-Z1 outlet 68 L/s (Defect #28)
 * - Proper event time-window intersection `end > warmup && start < totalH` (Defect #29)
 * - Independent seeded PRNG streams per process/asset (Defect #1)
 * - Single system fire reserve (108 m3 on PLANT) + 2% sediment (Defect #7)
 */

const M_PER_BAR = 10.197;

// Shared ASSUMPTIONS matching simulation/model.py
const SHARED_ASSUMPTIONS = {
  break_rate_ductile_per_km_yr: 0.095,
  break_rate_pe_per_km_yr: 0.007,
  break_repair_mean_h: 6.0,
  plant_mtbf_h: 1500.0,
  plant_mttr_h: 5.0,
  pump_mttf_h: 4000.0,
  pump_mttr_h: 8.0,
  tz1_outlet_ls: 68.0,
  dead_storage_frac: 0.02,
  default_warmup_h: 720,
};

// Exact diurnal shape from simulation/model.py:diurnal_profile() (Defect #23)
const DIURNAL_SHAPE = [
  0.45, 0.34, 0.29, 0.27, 0.31, 0.48, 0.82, 1.52, 1.75, 1.42,
  1.06, 0.92, 0.86, 0.82, 0.83, 0.88, 0.98, 1.18, 1.46, 1.60,
  1.31, 1.02, 0.72, 0.55,
];

function buildDiurnalProfile(kph: number): number[] {
  const m1 = DIURNAL_SHAPE.reduce((a, b) => a + b, 0) / 24;
  let prof = DIURNAL_SHAPE.map((x) => x / m1);
  const k = kph / Math.max(...prof);
  prof = prof.map((x) => x * k);
  const m2 = prof.reduce((a, b) => a + b, 0) / 24;
  return prof.map((x) => x / m2);
}

const Z1_FEEDERS = ['FEED-01', 'FEED-02', 'FEED-03'];
const RN_FEEDERS = ['FEED-05', 'FEED-06', 'FEED-11'];
const RH_FEEDERS = ['FEED-04', 'FEED-07', 'FEED-08', 'FEED-09', 'FEED-10'];

/** Deterministic 32-bit FNV-1a hash -> Mulberry32 PRNG stream per (seed, streamKey). */
function streamRng(seed: number, streamKey: string) {
  let h = 2166136261 ^ (seed >>> 0);
  for (let i = 0; i < streamKey.length; i++) {
    h ^= streamKey.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  let a = (h >>> 0) || 1;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function expovariate(rng: () => number, ratePerH: number): number {
  if (ratePerH <= 0) return 1e9;
  const u = Math.max(1e-12, 1 - rng());
  return -Math.log(u) / ratePerH;
}

function capacityLs(dnMm: number, vMaxMs: number): number {
  const r = dnMm / 2000;
  return Math.PI * r * r * vMaxMs * 1000;
}

function statSummary(vals: number[]) {
  const n = vals.length;
  if (n === 0) return { mean: 0, sd: 0, min: 0, max: 0, median: 0 };
  const mean = vals.reduce((a, b) => a + b, 0) / n;
  const sorted = [...vals].sort((a, b) => a - b);
  const mid = Math.floor(n / 2);
  const median = n % 2 === 1 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
  // Sample standard deviation (ddof=1, Defect #14)
  const variance = n > 1 ? vals.reduce((acc, v) => acc + (v - mean) ** 2, 0) / (n - 1) : 0;
  return {
    mean: Number(mean.toFixed(3)),
    sd: Number(Math.sqrt(variance).toFixed(3)),
    min: Number(sorted[0].toFixed(3)),
    max: Number(sorted[n - 1].toFixed(3)),
    median: Number(median.toFixed(3)),
  };
}

interface AreaSpec {
  id: string;
  name_ar: string;
  hayy: string;
  feeder: string;
  trunk: string;
  zone: number;
  pop: number;
  q_avg: number;
  elev_max: number;
  design_district_id: number | null;
}

interface FeederSpec {
  id: string;
  length_m: number;
  d_mm: number;
  material: 'ductile' | 'pe';
  hf: number;
  q_peak_ls: number;
}

interface PumpSpec {
  id: string;
  units: number;
  duty: number;
  standby: number;
  q: number;
  q_duty: number;
  q_max: number;
  head: number;
}

interface TankSpec {
  cap: number;
  init: number;
  dead: number;
  elev: number;
  depth: number;
  tower: number;
}

interface SegmentSpec {
  id: string;
  length_km: number;
  material: 'ductile' | 'pe';
  is_trunk: boolean;
  feeder?: string;
  priority_rank: number;
  travel_h: number;
}

interface FailureWindow {
  asset: string;
  kind: 'break' | 'plant_out' | 'pump_fail';
  dma?: string;
  start: number;
  end: number;
  queued_h: number;
  crew: number;
}

let cachedDesign: DesignData | null = null;

async function getDesign(explicitDesign?: DesignData): Promise<DesignData> {
  if (explicitDesign) {
    cachedDesign = explicitDesign;
    return explicitDesign;
  }
  if (cachedDesign) return cachedDesign;
  const res = await fetch(assetUrl('data/design_v27-final.json'), { cache: 'default' });
  if (!res.ok) throw new Error(`Failed to load design_v27-final.json (HTTP ${res.status})`);
  cachedDesign = (await res.json()) as DesignData;
  return cachedDesign;
}

function buildModelSpecs(D: DesignData) {
  const rawAreas = (D as unknown as { areas?: AreaSpec[] }).areas ?? [];
  const rawFeeders =
    (D as unknown as {
      physical_feeders?: { id: string; length_m: number; d_mm: number; material?: string; hf?: number; hf_m?: number; q_peak_ls?: number }[];
    }).physical_feeders ?? [];

  const criteria = (D.params as unknown as { criteria?: { v_max_ms?: number; fire_volume_m3?: number } }).criteria ?? {};
  const vMaxMs = Number(criteria.v_max_ms ?? 1.5);
  const fireM3 = Number(criteria.fire_volume_m3 ?? 108);
  const kph = Number(D.params.kph ?? 1.8);
  const zoneHgl = D.params.zone_hgl as Record<string, number>;
  const hglZ1 = Number(zoneHgl['1'] ?? 124);
  const hglZ2 = Number(zoneHgl['2'] ?? 136);
  const hglZ3 = Number(zoneHgl['3'] ?? 148);

  const areas: AreaSpec[] = rawAreas.map((a) => ({
    id: a.id,
    name_ar: a.name_ar,
    hayy: a.hayy,
    feeder: a.feeder,
    trunk: a.trunk ?? 'T1',
    zone: Number(a.zone ?? 1),
    pop: Number(a.pop ?? 0),
    q_avg: Number(a.q_avg ?? 0),
    elev_max: Number(a.elev_max ?? 90),
    design_district_id: a.design_district_id ?? null,
  }));

  const feederAreas: Record<string, AreaSpec[]> = {};
  const feeders: Record<string, FeederSpec> = {};
  for (const f of rawFeeders) {
    const dMm = Number(f.d_mm);
    const mat: 'ductile' | 'pe' = f.material === 'pe' || dMm < 300 ? 'pe' : 'ductile';
    feederAreas[f.id] = [];
    feeders[f.id] = {
      id: f.id,
      length_m: Number(f.length_m),
      d_mm: dMm,
      material: mat,
      hf: Number(f.hf ?? f.hf_m ?? 4.5),
      q_peak_ls: Number(f.q_peak_ls ?? 0),
    };
  }
  for (const fid of [...Z1_FEEDERS, ...RN_FEEDERS, ...RH_FEEDERS]) {
    if (!feederAreas[fid]) feederAreas[fid] = [];
    if (!feeders[fid]) {
      feeders[fid] = { id: fid, length_m: 1500, d_mm: 300, material: 'ductile', hf: 4.5, q_peak_ls: 40 };
    }
  }
  for (const a of areas) {
    if (!feederAreas[a.feeder]) feederAreas[a.feeder] = [];
    feederAreas[a.feeder].push(a);
  }
  for (const fid of Object.keys(feeders)) {
    const qSum = feederAreas[fid].reduce((s, a) => s + a.q_avg, 0);
    if (feeders[fid].q_peak_ls <= 0) feeders[fid].q_peak_ls = Math.max(1, qSum * 2.34);
  }

  // Real tank IDs from design.tanks: T-G1, T-G2, T-RN, T-RH, T-Z1, T-RE (Defect #25)
  const tankById = new Map(D.tanks.map((t) => [t.id, t]));
  const tg1 = tankById.get('T-G1');
  const tg2 = tankById.get('T-G2');
  const trn = tankById.get('T-RN');
  const trh = tankById.get('T-RH');
  const tz1 = tankById.get('T-Z1');
  const tre = tankById.get('T-RE');
  if (!tg1 || !tg2 || !trn || !trh || !tz1 || !tre) {
    throw new Error('Missing required tank definitions (T-G1, T-G2, T-RN, T-RH, T-Z1, T-RE) in design JSON');
  }

  const plantCap = Number(tg1.m3) + Number(tg2.m3);
  const tanks: Record<string, TankSpec> = {
    PLANT: {
      cap: plantCap,
      init: 0.25 * plantCap,
      dead: SHARED_ASSUMPTIONS.dead_storage_frac * plantCap + fireM3,
      elev: Number(tg1.elev),
      depth: 4.0,
      tower: 0,
    },
    'T-RN': {
      cap: Number(trn.m3),
      init: 0.25 * Number(trn.m3),
      dead: SHARED_ASSUMPTIONS.dead_storage_frac * Number(trn.m3),
      elev: Number(trn.elev),
      depth: 4.0,
      tower: 0,
    },
    'T-RH': {
      cap: Number(trh.m3),
      init: 0.25 * Number(trh.m3),
      dead: SHARED_ASSUMPTIONS.dead_storage_frac * Number(trh.m3),
      elev: Number(trh.elev),
      depth: 4.0,
      tower: 0,
    },
    'T-Z1': {
      cap: Number(tz1.m3),
      init: 0.25 * Number(tz1.m3),
      dead: SHARED_ASSUMPTIONS.dead_storage_frac * Number(tz1.m3),
      elev: Number(tz1.elev),
      depth: 4.0,
      tower: Number((tz1 as unknown as { tower_h?: number }).tower_h ?? 32),
    },
    'T-RE': {
      cap: Number(tre.m3),
      init: 0.8 * Number(tre.m3),
      dead: SHARED_ASSUMPTIONS.dead_storage_frac * Number(tre.m3),
      elev: Number(tre.elev),
      depth: 4.0,
      tower: 0,
    },
  };

  const pumps: Record<string, PumpSpec> = {};
  for (const p of D.pumps) {
    const units = Number((p as unknown as { units?: number }).units ?? 2);
    const duty = Math.max(1, units - 1);
    const q = Number((p as unknown as { q_ls?: number }).q_ls ?? 100);
    const head = Number((p as unknown as { head_m?: number }).head_m ?? 40);
    const qDuty = q * duty;
    pumps[p.id] = { id: p.id, units, duty, standby: units - duty, q, q_duty: qDuty, q_max: qDuty * 1.25, head };
  }

  const sched = new Map(D.pipe_schedule.map((r) => [r.id, r]));
  const m5Len = (Number(sched.get('M5-01')!.length_m) + Number(sched.get('M5-02')!.length_m)) / 1000;
  const trunkDn = {
    'MAN-01': Number(sched.get('MAN-01')!.dn_mm),
    'T1-A': Number(sched.get('T1-01')!.dn_mm),
    'T1-B': Number(sched.get('T1-02')!.dn_mm),
    M500: Number(sched.get('M5-01')!.dn_mm),
    H900: Number(sched.get('H9-01')!.dn_mm),
  };

  const segments: SegmentSpec[] = [
    { id: 'MAN-01', length_km: Number(sched.get('MAN-01')!.length_m) / 1000, material: 'ductile', is_trunk: true, priority_rank: 0, travel_h: 0.05 },
    { id: 'T1-A', length_km: Number(sched.get('T1-01')!.length_m) / 1000, material: 'ductile', is_trunk: true, priority_rank: 1, travel_h: 0.15 },
    { id: 'T1-B', length_km: Number(sched.get('T1-02')!.length_m) / 1000, material: 'ductile', is_trunk: true, priority_rank: 1, travel_h: 0.15 },
    { id: 'M500', length_km: m5Len, material: 'ductile', is_trunk: true, priority_rank: 1, travel_h: 0.30 },
    { id: 'H900', length_km: Number(sched.get('H9-01')!.length_m) / 1000, material: 'ductile', is_trunk: true, priority_rank: 1, travel_h: 0.35 },
  ];
  for (const f of Object.values(feeders)) {
    const popF = feederAreas[f.id].reduce((s, a) => s + a.pop, 0);
    segments.push({
      id: f.id,
      length_km: f.length_m / 1000,
      material: f.material,
      is_trunk: false,
      feeder: f.id,
      priority_rank: popF > 10000 ? 2 : 3,
      travel_h: 0.28,
    });
  }

  return {
    basePop: Number(D.params.pop),
    plantLs: Number((D.params as unknown as { plant_ls?: number }).plant_ls ?? 405),
    version: String(D.params.version ?? 'v27'),
    vMaxMs,
    hglZ1,
    hglZ2,
    hglZ3,
    profile: buildDiurnalProfile(kph),
    trunkDn,
    areas,
    feeders,
    feederAreas,
    tanks,
    pumps,
    segments,
  };
}

function generateFailures(
  specs: ReturnType<typeof buildModelSpecs>,
  params: SimulationInputParams,
  seed: number,
  totalH: number,
  warmup: number,
): FailureWindow[] {
  const disable = new Set(params.disable ?? []);
  const rawEvents: {
    asset: string;
    kind: 'break' | 'plant_out' | 'pump_fail';
    dma?: string;
    t: number;
    repair_h: number;
    priority: number;
    travel_h: number;
  }[] = [];

  const breakScale = Math.max(0, Number(params.break_scale ?? 1));
  const repairMean = Math.max(0.5, Number(params.break_repair_mean_h ?? SHARED_ASSUMPTIONS.break_repair_mean_h));

  // Independent RNG stream per pipe segment using per-material break rates (Defects #1, #26)
  if (!disable.has('breaks') && breakScale > 0) {
    for (const seg of specs.segments) {
      const rng = streamRng(seed, `pipe:${seg.id}`);
      const rateKmYr =
        seg.material === 'ductile'
          ? SHARED_ASSUMPTIONS.break_rate_ductile_per_km_yr
          : SHARED_ASSUMPTIONS.break_rate_pe_per_km_yr;
      const rateH = (seg.length_km * rateKmYr * breakScale) / 8760;
      let t = expovariate(rng, rateH);
      while (t < totalH) {
        const rep = Math.max(0.5, expovariate(rng, 1 / repairMean));
        const prio =
          params.dispatch_policy === 'fcfs'
            ? t
            : params.dispatch_policy === 'nearest'
              ? seg.travel_h
              : seg.priority_rank;
        rawEvents.push({
          asset: seg.id,
          kind: 'break',
          dma: seg.feeder,
          t,
          repair_h: rep,
          priority: prio,
          travel_h: seg.travel_h,
        });
        t += rep + expovariate(rng, rateH);
      }
    }
  }

  // Independent plant RNG stream using documented MTBF=1,500 h, MTTR=5 h (Defects #1, #27)
  if (!disable.has('plant')) {
    const rng = streamRng(seed, 'plant');
    const plantRateH = 1.0 / SHARED_ASSUMPTIONS.plant_mtbf_h;
    let t = expovariate(rng, plantRateH);
    while (t < totalH) {
      const rep = params.power_outage
        ? 4 + rng() * 12
        : Math.max(0.5, expovariate(rng, 1 / SHARED_ASSUMPTIONS.plant_mttr_h));
      rawEvents.push({
        asset: 'PLANT',
        kind: 'plant_out',
        t,
        repair_h: rep,
        priority: 0,
        travel_h: 0,
      });
      t += rep + expovariate(rng, plantRateH);
    }
  }

  // Independent pump-unit RNG streams using documented MTTF=4,000 h, MTTR=8 h (Defects #1, #27)
  if (!disable.has('pumps')) {
    for (const pg of Object.values(specs.pumps)) {
      for (let u = 0; u < pg.units; u++) {
        const rng = streamRng(seed, `pump:${pg.id}:${u}`);
        const rateH = 1.0 / SHARED_ASSUMPTIONS.pump_mttf_h;
        let t = expovariate(rng, rateH);
        while (t < totalH) {
          const rep = Math.max(0.5, expovariate(rng, 1 / SHARED_ASSUMPTIONS.pump_mttr_h));
          rawEvents.push({
            asset: pg.id,
            kind: 'pump_fail',
            t,
            repair_h: rep,
            priority: 1,
            travel_h: 0.2,
          });
          t += rep + expovariate(rng, rateH);
        }
      }
    }
  }

  rawEvents.sort((a, b) => a.t - b.t);

  const nCrews = Math.max(1, Math.min(10, Math.round(params.n_repair_crews ?? 2)));
  const crewFreeAt = new Array<number>(nCrews).fill(0);
  const windows: FailureWindow[] = [];

  for (const ev of rawEvents) {
    if (ev.kind === 'plant_out') {
      windows.push({
        asset: ev.asset,
        kind: ev.kind,
        start: ev.t,
        end: ev.t + ev.repair_h,
        queued_h: 0,
        crew: 0,
      });
      continue;
    }
    let bestCrew = 0;
    for (let c = 1; c < nCrews; c++) {
      if (crewFreeAt[c] < crewFreeAt[bestCrew]) bestCrew = c;
    }
    const dispatchStart = Math.max(ev.t, crewFreeAt[bestCrew]);
    const queuedH = Math.max(0, dispatchStart - ev.t);
    const travel = params.dispatch_policy && params.dispatch_policy !== 'fcfs' ? ev.travel_h : 0;
    const finish = dispatchStart + travel + ev.repair_h;
    crewFreeAt[bestCrew] = finish;
    windows.push({
      asset: ev.asset,
      kind: ev.kind,
      dma: ev.dma,
      start: ev.t,
      end: finish,
      queued_h: Number(queuedH.toFixed(2)),
      crew: bestCrew + 1,
    });
  }

  // Proper counted-window intersection (Defect #29)
  return windows.filter((w) => w.end > warmup && w.start < totalH);
}

function runSingleReplication(
  specs: ReturnType<typeof buildModelSpecs>,
  params: SimulationInputParams,
  seed: number,
  recordSeries: boolean,
) {
  const hours = Math.max(24, Math.min(8760, Math.round(params.hours ?? 8760)));
  const warmup = Math.max(0, Math.min(720, Math.round(params.warmup ?? SHARED_ASSUMPTIONS.default_warmup_h)));
  const totalH = hours + warmup;
  const popScale = Math.max(0.1, Number(params.population ?? specs.basePop) / specs.basePop);
  const controlPolicy = params.control_policy ?? 'hysteresis';
  const enableAgents = Boolean(params.enable_agents);
  const nTankers = enableAgents ? Math.max(0, Math.min(20, Math.round(params.n_tankers ?? 4))) : 0;

  const failures = generateFailures(specs, params, seed, totalH, warmup);

  const lvl: Record<string, number> = {};
  for (const [k, t] of Object.entries(specs.tanks)) lvl[k] = t.init;

  const valveOpen: Record<string, boolean> = { Z1: true, RN: true, RH: true };
  const lastToggle: Record<string, number> = { Z1: -99, RN: -99, RH: -99 };

  const hhCap: Record<string, number> = {};
  const hhLvl: Record<string, number> = {};
  for (const a of specs.areas) {
    const cap = (a.pop / 4.2) * 0.5;
    hhCap[a.id] = cap;
    hhLvl[a.id] = cap;
  }

  let shortageHours = 0;
  let shortageM3 = 0;
  let breaksCount = 0;
  let breakHours = 0;
  let plantOutHours = 0;
  const tankMin: Record<string, number> = {};
  const tankDeadH: Record<string, number> = {};
  for (const k of Object.keys(specs.tanks)) {
    tankMin[k] = specs.tanks[k].cap;
    tankDeadH[k] = 0;
  }

  const feederShortH: Record<string, number> = {};
  const feederShortM3: Record<string, number> = {};
  const feederPressH: Record<string, number> = {};
  const feederMinP: Record<string, number> = {};
  const feederEvents: Record<string, number> = {};
  const prevShortF: Record<string, boolean> = {};
  for (const fid of Object.keys(specs.feeders)) {
    feederShortH[fid] = 0;
    feederShortM3[fid] = 0;
    feederPressH[fid] = 0;
    feederMinP[fid] = 99;
    feederEvents[fid] = 0;
    prevShortF[fid] = false;
  }

  const hourlyT: number[] = [];
  const hourlyDemandLs: number[] = [];
  const hourlyTanks: { PLANT: number[]; 'T-RN': number[]; 'T-RH': number[]; 'T-Z1': number[]; 'T-RE': number[] } = {
    PLANT: [],
    'T-RN': [],
    'T-RH': [],
    'T-Z1': [],
    'T-RE': [],
  };
  const hourlyShortDmas: string[][] = [];

  for (const f of failures) {
    if (f.kind === 'break' && f.start >= warmup && f.start < totalH) {
      breaksCount += 1;
    }
  }

  const z1List = params.dma01_on_rh ? ['FEED-02', 'FEED-03'] : Z1_FEEDERS;
  const rhList = params.dma01_on_rh ? [...RH_FEEDERS, 'FEED-01'] : RH_FEEDERS;
  const z1MeanLs = z1List.reduce(
    (s, fid) => s + specs.feederAreas[fid].reduce((a, x) => a + x.q_avg, 0) * popScale,
    0,
  );

  // Daily & hourly stochastic demand factors matching model.py (Defect #23)
  const rngDem = streamRng(seed, 'demand');
  const gauss = (mean: number, sd: number) => {
    const u1 = Math.max(1e-12, rngDem());
    const u2 = rngDem();
    return mean + sd * Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
  };
  const nDays = Math.floor(totalH / 24) + 2;
  const dayFactor: number[] = [];
  for (let d = 0; d < nDays; d++) {
    dayFactor.push(Math.min(1.35, Math.max(0.70, gauss(1.0, 0.14))));
  }
  const hourSig = 0.07;
  const hourMu = -0.5 * hourSig * hourSig;
  const feederNoise: Record<string, number[]> = {};
  for (const fid of Object.keys(specs.feeders)) {
    const arr: number[] = [];
    for (let h = 0; h < totalH; h++) arr.push(Math.exp(gauss(hourMu, hourSig)));
    feederNoise[fid] = arr;
  }

  for (let h = 0; h < totalH; h++) {
    const counted = h >= warmup;
    const hOfDay = h % 24;
    const prof = specs.profile[hOfDay];

    let plantUp = true;
    const brokenPipes = new Set<string>();
    const failedPumps: Record<string, number> = {};
    for (const w of failures) {
      if (h >= w.start && h < w.end) {
        if (w.kind === 'plant_out') plantUp = false;
        else if (w.kind === 'break') brokenPipes.add(w.asset);
        else if (w.kind === 'pump_fail') failedPumps[w.asset] = (failedPumps[w.asset] ?? 0) + 1;
      }
    }
    if (counted && !plantUp) plantOutHours += 1;
    if (counted && brokenPipes.size > 0) breakHours += 1;

    const groupCap = (pid: string) => {
      const pg = specs.pumps[pid];
      const lostStatic = params.lost_pump_group === pid ? 1 : 0;
      const availUnits = Math.max(0, pg.units - lostStatic - (failedPumps[pid] ?? 0));
      return Math.min(availUnits, pg.duty) * pg.q;
    };

    const dwellH = controlPolicy === 'legacy' ? 1 : 4;
    for (const [key, tid] of [
      ['Z1', 'T-Z1'],
      ['RN', 'T-RN'],
      ['RH', 'T-RH'],
    ] as const) {
      const frac = lvl[tid] / specs.tanks[tid].cap;
      const isNight = prof < 0.7;
      const lo = controlPolicy === 'legacy' ? 0.88 : controlPolicy === 'demand_aware' && isNight ? 0.80 : 0.68;
      const hi = controlPolicy === 'legacy' ? 0.98 : 0.96;
      if (h - lastToggle[key] >= dwellH) {
        if (!valveOpen[key] && frac <= lo) {
          valveOpen[key] = true;
          lastToggle[key] = h;
        } else if (valveOpen[key] && frac >= hi) {
          valveOpen[key] = false;
          lastToggle[key] = h;
        }
      }
    }

    const demFeeder: Record<string, number> = {};
    let totDemandLs = 0;
    const df = dayFactor[Math.floor(h / 24)];
    for (const fid of Object.keys(specs.feeders)) {
      const q = specs.feederAreas[fid].reduce((s, a) => s + a.q_avg, 0) * popScale * prof * df * feederNoise[fid][h];
      demFeeder[fid] = q;
      totDemandLs += q;
    }

    const dZ1 = z1List.reduce((s, fid) => s + demFeeder[fid], 0);
    const dRn = RN_FEEDERS.reduce((s, fid) => s + demFeeder[fid], 0);
    const dRh = rhList.reduce((s, fid) => s + demFeeder[fid], 0);

    const manOk = !brokenPipes.has('MAN-01');
    const t1Cap = manOk
      ? (brokenPipes.has('T1-A') ? 0 : capacityLs(specs.trunkDn['T1-A'], specs.vMaxMs)) +
        (brokenPipes.has('T1-B') ? 0 : capacityLs(specs.trunkDn['T1-B'], specs.vMaxMs))
      : 0;
    const m5Cap = manOk && !brokenPipes.has('M500') ? capacityLs(specs.trunkDn.M500, specs.vMaxMs) : 0;
    const h9Cap = manOk && !brokenPipes.has('H900') ? capacityLs(specs.trunkDn.H900, specs.vMaxMs) : 0;

    // Zone 1 peak shaving using declared 68 L/s outlet (Defect #28)
    const tz1Avail = Math.max(0, lvl['T-Z1'] - specs.tanks['T-Z1'].dead) / 3.6;
    const tz1PeakShave =
      controlPolicy === 'legacy'
        ? 0
        : Math.max(0, Math.min(dZ1 - z1MeanLs, SHARED_ASSUMPTIONS.tz1_outlet_ls, tz1Avail));
    const p05Open = valveOpen.Z1 && tz1PeakShave <= 1e-6;
    const p05Req = p05Open ? Math.min(groupCap('P-05'), Math.max(0, specs.tanks['T-Z1'].cap - lvl['T-Z1']) / 3.6) : 0;
    const zone1Need = Math.max(0, dZ1 - tz1PeakShave) + p05Req;

    const prod = plantUp ? specs.plantLs : 0;
    const p01Cap = groupCap('P-01');
    const plantAvail = Math.min(p01Cap, Math.max(0, lvl.PLANT - specs.tanks.PLANT.dead) / 3.6);
    const fT1 = Math.min(zone1Need, t1Cap, plantAvail);
    const rem = Math.max(0, plantAvail - fT1);
    const m5Req = valveOpen.RN ? Math.min(m5Cap, dRn + Math.max(0, specs.tanks['T-RN'].cap - lvl['T-RN']) / 3.6) : 0;
    const h9Req = valveOpen.RH ? Math.min(h9Cap, dRh + Math.max(0, specs.tanks['T-RH'].cap - lvl['T-RH']) / 3.6) : 0;
    const reqTot = m5Req + h9Req;
    const share = reqTot > 0 ? Math.min(1, rem / reqTot) : 0;
    const fM5 = m5Req * share;
    const fH9 = h9Req * share;
    const outletQ = fT1 + fM5 + fH9;

    const adjust = (tid: string, deltaM3: number) => {
      const t = specs.tanks[tid];
      lvl[tid] = Math.max(t.dead, Math.min(t.cap, lvl[tid] + deltaM3));
    };
    adjust('PLANT', (prod - outletQ) * 3.6);

    const p05Fill = Math.min(p05Req, fT1);
    const directZ1 = fT1 - p05Fill;
    if (p05Fill > 0) adjust('T-Z1', p05Fill * 3.6);
    const tz1Out = Math.max(0, Math.min(dZ1 - directZ1, SHARED_ASSUMPTIONS.tz1_outlet_ls, tz1Avail));
    if (tz1Out > 0) adjust('T-Z1', -tz1Out * 3.6);
    const supZ1 = Math.min(dZ1, directZ1 + tz1Out);

    // Elevated T-Z1 surface (132..136 m, Defect #25 & #39)
    const tz1Base = specs.tanks['T-Z1'].elev + specs.tanks['T-Z1'].tower - specs.tanks['T-Z1'].depth;
    const surfaceTz1 = tz1Base + specs.tanks['T-Z1'].depth * (lvl['T-Z1'] / specs.tanks['T-Z1'].cap);
    const hglZ1Eff = Math.max(
      directZ1 > 0.01 ? specs.hglZ1 : 0,
      tz1Out > 0.01 ? Math.min(specs.hglZ1, surfaceTz1 - 1.0) : 0,
    );

    const p02Max = specs.pumps['P-02'].q_max * (groupCap('P-02') / Math.max(1, specs.pumps['P-02'].q_duty));
    const rnAvail = Math.max(0, lvl['T-RN'] - specs.tanks['T-RN'].dead) / 3.6 + fM5;
    const rnDel = Math.max(0, Math.min(dRn, p02Max, rnAvail));
    adjust('T-RN', (fM5 - rnDel) * 3.6);

    const p03Max = specs.pumps['P-03'].q_max * (groupCap('P-03') / Math.max(1, specs.pumps['P-03'].q_duty));
    const rhAvail = Math.max(0, lvl['T-RH'] - specs.tanks['T-RH'].dead) / 3.6 + fH9;
    const rhDel = Math.max(0, Math.min(dRh, p03Max, rhAvail));
    adjust('T-RH', (fH9 - rhDel) * 3.6);

    const p04Cap = groupCap('P-04');

    const shortFeedersThisH: string[] = [];
    let anyShort = false;
    let tankerBudgetM3 = nTankers * 12;

    for (const fid of Object.keys(specs.feeders)) {
      const dF = demFeeder[fid];
      const isBroken = brokenPipes.has(fid);
      let servedF = 0;
      let hgl = 0;
      if (!isBroken) {
        if (z1List.includes(fid)) {
          servedF = dZ1 > 0 ? dF * (supZ1 / dZ1) : 0;
          hgl = supZ1 > 0.01 ? hglZ1Eff : 0;
        } else if (RN_FEEDERS.includes(fid)) {
          servedF = dRn > 0 ? dF * (rnDel / dRn) : 0;
          if (fid === 'FEED-11') servedF = Math.min(servedF, p04Cap);
          hgl = servedF > 0.01 ? (fid === 'FEED-11' ? specs.hglZ3 : specs.hglZ2) : 0;
        } else {
          servedF = dRh > 0 ? dF * (rhDel / dRh) : 0;
          hgl = servedF > 0.01 ? specs.hglZ3 : 0;
        }
      }
      servedF = Math.min(servedF, dF);
      let unmetM3 = Math.max(0, dF - servedF) * 3.6;

      if (enableAgents && unmetM3 > 0.1) {
        for (const a of specs.feederAreas[fid]) {
          const shareA = dF > 0 ? (a.q_avg * popScale * prof) / dF : 0;
          const uA = unmetM3 * shareA;
          const drawn = Math.min(uA, hhLvl[a.id]);
          hhLvl[a.id] -= drawn;
          unmetM3 -= drawn;
        }
        if (unmetM3 > 1 && tankerBudgetM3 > 0) {
          const relief = Math.min(unmetM3, tankerBudgetM3);
          tankerBudgetM3 -= relief;
          unmetM3 -= relief;
        }
      } else if (enableAgents && unmetM3 <= 0.1) {
        for (const a of specs.feederAreas[fid]) {
          hhLvl[a.id] = Math.min(hhCap[a.id], hhLvl[a.id] + hhCap[a.id] * 0.25);
        }
      }

      const fspec = specs.feeders[fid];
      const hf = fspec.q_peak_ls > 0 ? fspec.hf * (Math.max(servedF, 1e-6) / fspec.q_peak_ls) ** 1.852 : 0;
      const eMax = Math.max(...specs.feederAreas[fid].map((a) => a.elev_max), 90);
      const pBar = hgl > 0 && servedF > 1e-6 ? Math.max(0, (hgl - hf - eMax) / M_PER_BAR - 1.0) : 0;
      const isShort = unmetM3 > 0.01 * dF * 3.6 && dF > 0.05;

      if (counted) {
        if (isShort) {
          anyShort = true;
          shortFeedersThisH.push(fid);
          feederShortH[fid] += 1;
          feederShortM3[fid] += unmetM3;
          shortageM3 += unmetM3;
          if (!prevShortF[fid]) feederEvents[fid] += 1;
        }
        if (pBar < 1.5) feederPressH[fid] += 1;
        if (pBar < feederMinP[fid]) feederMinP[fid] = pBar;
      }
      prevShortF[fid] = isShort;
    }

    if (counted) {
      if (anyShort) shortageHours += 1;
      for (const k of Object.keys(specs.tanks)) {
        if (lvl[k] < tankMin[k]) tankMin[k] = lvl[k];
        if (lvl[k] <= specs.tanks[k].dead + 1) tankDeadH[k] += 1;
      }
      if (recordSeries) {
        hourlyT.push(h - warmup);
        hourlyDemandLs.push(Number(totDemandLs.toFixed(2)));
        for (const k of ['PLANT', 'T-RN', 'T-RH', 'T-Z1', 'T-RE'] as const) {
          hourlyTanks[k].push(Number(lvl[k].toFixed(1)));
        }
        hourlyShortDmas.push(shortFeedersThisH);
      }
    }
  }

  const eventsOut: TimeseriesData['events'] = recordSeries
    ? failures
        .filter((f) => f.end > warmup && f.start < totalH)
        .map((f) => ({
          t: Number(Math.max(0, f.start - warmup).toFixed(2)),
          kind: f.kind,
          asset: f.asset,
          dma: f.dma ?? null,
          duration_h: Number(Math.max(0.5, Math.min(totalH, f.end) - Math.max(warmup, f.start)).toFixed(2)),
          queued_h: f.queued_h,
          crew: f.crew || null,
        }))
    : [];

  return {
    shortageHours,
    shortageM3,
    breaksCount,
    breakHours,
    plantOutHours,
    tankMin,
    tankDeadH,
    feederShortH,
    feederShortM3,
    feederPressH,
    feederMinP,
    feederEvents,
    hourly: { t: hourlyT, demand_ls: hourlyDemandLs, tanks: hourlyTanks, short_dmas: hourlyShortDmas },
    events: eventsOut,
  };
}

/**
 * Run a parameterized Monte Carlo simulation directly in the browser (TypeScript port of model.py).
 */
export async function runBrowserSimulation(
  params: SimulationInputParams,
  onStatus?: (s: string) => void,
  explicitDesign?: DesignData,
): Promise<CustomSimulationRun> {
  const t0 = performance.now();
  const D = await getDesign(explicitDesign);
  const specs = buildModelSpecs(D);

  const nReps = Math.max(1, Math.min(15, Math.round(params.n_reps ?? 3)));
  const seed0 = Math.max(1, Math.round(params.seed ?? 1));
  const hours = Math.max(24, Math.min(8760, Math.round(params.hours ?? 8760)));
  const warmup = Math.max(0, Math.min(720, Math.round(params.warmup ?? SHARED_ASSUMPTIONS.default_warmup_h)));

  onStatus?.(`جارٍ تنفيذ محرك المتصفح (TypeScript Port: ${nReps} تكرار × ${hours} ساعة)...`);
  await new Promise((r) => setTimeout(r, 10));

  const reps = [];
  for (let i = 0; i < nReps; i++) {
    reps.push(runSingleReplication(specs, params, seed0 + i, i === 0));
  }

  const dmaMc: ResultsData['monte_carlo']['dma'] = {};
  for (const fid of Object.keys(specs.feeders)) {
    const sh = reps.map((r) => r.feederShortH[fid]);
    const sm3 = reps.map((r) => r.feederShortM3[fid]);
    const ph = reps.map((r) => r.feederPressH[fid]);
    const ev = reps.map((r) => r.feederEvents[fid]);
    const mp = reps.map((r) => (r.feederMinP[fid] < 90 ? r.feederMinP[fid] : 2.5));
    const entry = {
      short_hours_mean: statSummary(sh).mean,
      short_hours_sd: statSummary(sh).sd,
      short_hours_max: statSummary(sh).max,
      short_m3_mean: statSummary(sm3).mean,
      pressure_hours_mean: statSummary(ph).mean,
      pressure_hours_sd: statSummary(ph).sd,
      pressure_hours_max: statSummary(ph).max,
      events_mean: statSummary(ev).mean,
      min_pressure_mean: statSummary(mp).mean,
      min_pressure_worst: statSummary(mp).min,
    };
    dmaMc[fid] = entry;
    dmaMc[fid.replace(/^FEED-/, 'DMA-')] = entry;
  }

  const tanksMc: ResultsData['monte_carlo']['tanks'] = {};
  for (const [k, t] of Object.entries(specs.tanks)) {
    const mins = reps.map((r) => r.tankMin[k]);
    const bd = reps.map((r) => r.tankDeadH[k]);
    tanksMc[k] = {
      cap: t.cap,
      dead: t.dead,
      min_mean: statSummary(mins).mean,
      min_worst: statSummary(mins).min,
      hours_at_dead_mean: statSummary(bd).mean,
      pct_empty_years: Number(((100 * bd.filter((x) => x > 0).length) / reps.length).toFixed(1)),
    };
  }

  const elapsedS = Number(((performance.now() - t0) / 1000).toFixed(3));
  const nowIso = new Date().toISOString();
  const runId = `browser-ts-${Math.random().toString(16).slice(2, 8)}`;

  return {
    run_id: runId,
    generated_at: nowIso,
    elapsed_s: elapsedS,
    model_version: 'browser-ts-port-v28.1',
    design_version: specs.version,
    inputs: {
      ...params,
      pop_scale: Number(((params.population ?? specs.basePop) / specs.basePop).toFixed(4)),
    },
    monte_carlo: {
      shortage_hours: statSummary(reps.map((r) => r.shortageHours)),
      breaks: statSummary(reps.map((r) => r.breaksCount)),
      shortage_m3: statSummary(reps.map((r) => r.shortageM3)),
      plant_out_hours: statSummary(reps.map((r) => r.plantOutHours)),
      break_hours: statSummary(reps.map((r) => r.breakHours)),
      dma: dmaMc,
      districts: {},
      tanks: tanksMc,
      availability_sim: {},
      hours_total: hours * nReps,
      n_reps: nReps,
      hours_per_rep: hours,
      warmup_h: warmup,
    },
    timeseries: {
      meta: {
        design_version: specs.version,
        generated_at: nowIso,
        seed: seed0,
        hours,
        rep: 0,
      },
      hourly: reps[0].hourly,
      events: reps[0].events,
    },
  };
}
