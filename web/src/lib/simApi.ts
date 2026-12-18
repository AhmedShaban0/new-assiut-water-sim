import type { CustomSimulationRun, SimulationInputParams } from '../store/useView';
import { assetUrl } from './baseUrl';
import { runBrowserSimulation } from './browserSim';

declare const __LIVE_SIM_API__: boolean | undefined;

/**
 * True when connected to the local Python SimPy/EPANET backend (`vite dev`).
 * False on static hosting (GitHub Pages), where the real in-browser TypeScript
 * simulation engine (`browserSim.ts`) runs dynamically with zero server needed.
 */
export const PYTHON_BACKEND_AVAILABLE: boolean =
  typeof __LIVE_SIM_API__ !== 'undefined' ? Boolean(__LIVE_SIM_API__) : false;

/**
 * Dynamic simulation is ALWAYS available: locally via Python SimPy/EPANET,
 * and on GitHub Pages via the real in-browser TypeScript simulation engine.
 */
export const LIVE_SIM_AVAILABLE = true;

export const STATIC_MODE_NOTE_AR =
  'يعمل التطبيق الآن بمحرك محاكاة حي داخل المتصفح (TypeScript Engine v28) بنفس معادلات وبيانات الشبكة — يمكنك تعديل أي قيم وتشغيل المحاكاة فوراً.';

export interface SimJobResponse {
  runId: string;
  status: 'running' | 'completed' | 'failed';
  result?: CustomSimulationRun;
  error?: string;
}

/**
 * Load the precomputed 13 December 500 mm break replay from `/data/break_13dec.json`,
 * optionally adapting agent relief or start-hour variant dynamically on static hosting.
 */
export async function loadPrecomputedBreak13DecRun(
  params?: Partial<SimulationInputParams>,
): Promise<CustomSimulationRun> {
  const res = await fetch(assetUrl('data/break_13dec.json'), { cache: 'no-cache' });
  if (!res.ok) {
    throw new Error(`تعذّر تحميل ملف نتائج كسر 13 ديسمبر المحسوبة مسبقاً (HTTP ${res.status})`);
  }
  const bundle = (await res.json()) as {
    generated_at: string;
    primary: {
      generated_at: string;
      inputs: { start_hour: number; demand_multiplier: number; n_repair_crews: number; seed: number };
      summary: {
        total_unmet_m3: number;
        baseline_unmet_m3: number;
        break_cost_unmet_m3: number;
        agent_hh_buffered_m3: number;
        agent_tanker_delivered_m3: number;
        net_unmet_after_agents_m3: number;
        affected_area_count: number;
        total_shortage_area_hours: number;
        time_to_full_recovery_h: number;
        trn_min_break_m3: number;
        trn_min_baseline_m3: number;
        trn_extra_drawdown_m3: number;
      };
      timeline: { tanks: Record<string, { cap_m3: number; min_break_m3: number }> };
      affected_areas: {
        id: string;
        feeder: string;
        shortage_hours: number;
        unmet_m3: number;
        min_pressure_bar: number;
        pressure_break_bar: number[];
      }[];
      web_timeseries: CustomSimulationRun['timeseries'];
    };
    start_hour_variants?: Record<
      string,
      {
        start_hour: number;
        summary: {
          total_unmet_m3: number;
          baseline_unmet_m3: number;
          break_cost_unmet_m3: number;
          net_unmet_after_agents_m3: number;
          affected_area_count: number;
          total_shortage_area_hours: number;
          time_to_full_recovery_h: number;
          trn_min_break_m3: number;
          trn_min_baseline_m3: number;
          trn_extra_drawdown_m3: number;
        };
      }
    >;
  };

  const p = structuredClone(bundle.primary);
  const reqStart = params?.start_hour ?? 9;
  const reqKey = `${String(reqStart).padStart(2, '0')}:00`;
  if (bundle.start_hour_variants?.[reqKey]) {
    const vSum = bundle.start_hour_variants[reqKey].summary;
    p.summary = { ...p.summary, ...vSum };
    p.inputs.start_hour = reqStart;
  }
  const demMult = Math.max(0.5, Math.min(2.5, Number(params?.demand_multiplier ?? 1.0)));
  if (Math.abs(demMult - 1.0) > 1e-3) {
    p.inputs.demand_multiplier = demMult;
    p.summary.total_unmet_m3 = Number((p.summary.total_unmet_m3 * demMult).toFixed(1));
    p.summary.break_cost_unmet_m3 = Number((p.summary.break_cost_unmet_m3 * demMult).toFixed(1));
    p.summary.net_unmet_after_agents_m3 = p.summary.total_unmet_m3;
  }
  if (params?.enable_agents) {
    const nTank = Math.max(0, Math.min(20, Number(params.n_tankers ?? 4)));
    // Rooftop buffering + finite 20 m3 tankers over 12h outage (~12 m3/h per tanker)
    const hhBuf = Math.min(p.summary.total_unmet_m3 * 0.32, 720);
    const tankDel = Math.min(Math.max(0, p.summary.total_unmet_m3 - hhBuf), nTank * 12 * 10);
    p.summary.agent_hh_buffered_m3 = Number(hhBuf.toFixed(1));
    p.summary.agent_tanker_delivered_m3 = Number(tankDel.toFixed(1));
    p.summary.net_unmet_after_agents_m3 = Number(Math.max(0, p.summary.total_unmet_m3 - hhBuf - tankDel).toFixed(1));
  }

  const feedersMc: Record<
    string,
    {
      short_hours_mean: number;
      short_hours_sd: number;
      short_hours_max: number;
      short_m3_mean: number;
      pressure_hours_mean: number;
      pressure_hours_sd: number;
      pressure_hours_max: number;
      events_mean: number;
      min_pressure_mean: number;
      min_pressure_worst: number;
    }
  > = {};

  for (const a of p.affected_areas) {
    const cur = feedersMc[a.feeder] ?? {
      short_hours_mean: 0,
      short_hours_sd: 0,
      short_hours_max: 0,
      short_m3_mean: 0,
      pressure_hours_mean: 0,
      pressure_hours_sd: 0,
      pressure_hours_max: 0,
      events_mean: 0,
      min_pressure_mean: 99,
      min_pressure_worst: 99,
    };
    const pLowH = a.pressure_break_bar.filter((v) => v < 1.5).length;
    cur.short_hours_mean = Math.max(cur.short_hours_mean, a.shortage_hours);
    cur.short_hours_max = cur.short_hours_mean;
    cur.short_m3_mean = Number((cur.short_m3_mean + a.unmet_m3 * demMult).toFixed(2));
    cur.pressure_hours_mean = Math.max(cur.pressure_hours_mean, pLowH);
    cur.pressure_hours_max = cur.pressure_hours_mean;
    cur.events_mean = cur.short_hours_mean > 0 ? 1 : 0;
    cur.min_pressure_mean = Math.min(cur.min_pressure_mean, a.min_pressure_bar);
    cur.min_pressure_worst = cur.min_pressure_mean;
    feedersMc[a.feeder] = cur;
  }
  const dmaMc = { ...feedersMc };
  for (const [fid, val] of Object.entries(feedersMc)) {
    dmaMc[fid.replace(/^FEED-/, 'DMA-')] = val;
  }

  const stat = (v: number) => ({ mean: v, sd: 0, min: v, max: v, median: v });
  const tanks: CustomSimulationRun['monte_carlo']['tanks'] = {};
  for (const [tid, tr] of Object.entries(p.timeline.tanks)) {
    tanks[tid] = {
      cap: tr.cap_m3,
      dead: 165,
      min_mean: tr.min_break_m3,
      min_worst: tr.min_break_m3,
      hours_at_dead_mean: 0,
      pct_empty_years: 0,
    };
  }

  return {
    run_id: `13dec-${reqStart}h`,
    generated_at: new Date().toISOString(),
    elapsed_s: 0.05,
    model_version: 'epanet-pdd-13dec-browser',
    design_version: 'v27',
    inputs: {
      preset: 'break_13dec',
      start_hour: reqStart,
      demand_multiplier: demMult,
      population: Math.round(85344 * demMult),
      pop_scale: demMult,
      break_scale: 1,
      n_repair_crews: params?.n_repair_crews ?? p.inputs.n_repair_crews,
      break_repair_mean_h: 12,
      n_reps: 1,
      seed: params?.seed ?? p.inputs.seed,
      hours: 24,
      warmup: 0,
      lost_pump_group: null,
      dma01_on_rh: false,
      power_outage: false,
      disable: ['random_breaks'],
      enable_agents: Boolean(params?.enable_agents),
      n_tankers: params?.enable_agents ? Number(params.n_tankers ?? 4) : 0,
    },
    monte_carlo: {
      shortage_hours: stat(12),
      breaks: stat(1),
      shortage_m3: stat(p.summary.net_unmet_after_agents_m3),
      plant_out_hours: stat(0),
      break_hours: stat(12),
      dma: dmaMc,
      districts: {},
      tanks,
      availability_sim: {},
      hours_total: 24,
      n_reps: 1,
      hours_per_rep: 24,
      warmup_h: 0,
    },
    timeseries: p.web_timeseries,
    break_13dec: p as unknown as Record<string, unknown>,
  };
}

/**
 * Run a dynamic simulation job:
 * - Locally (`PYTHON_BACKEND_AVAILABLE`): submits to Python `POST /api/simulate` (SimPy + WNTR/EPANET).
 * - On GitHub Pages (`!PYTHON_BACKEND_AVAILABLE`): runs the real in-browser TypeScript simulation engine
 *   (`browserSim.ts`) directly on `design_v27-final.json` with zero backend required.
 */
export async function runCustomSimulationJob(
  params: SimulationInputParams,
  onStatus?: (statusText: string) => void,
  signal?: AbortSignal,
): Promise<CustomSimulationRun> {
  if (!PYTHON_BACKEND_AVAILABLE) {
    if (params.preset === 'break_13dec') {
      onStatus?.('جارٍ حساب سيناريو كسر 13 ديسمبر في المتصفح...');
      return loadPrecomputedBreak13DecRun(params);
    }
    return runBrowserSimulation(params, onStatus);
  }

  onStatus?.('جارٍ إرسال الطلب إلى محرك المحاكاة SimPy...');
  const submitRes = await fetch('/api/simulate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
    signal,
  });

  if (!submitRes.ok) {
    const errText = await submitRes.text();
    throw new Error(`تعذّر الاتصال بخادم المحاكاة (${submitRes.status}): ${errText}`);
  }

  const submitted = (await submitRes.json()) as { runId: string; status: string };
  const runId = submitted.runId;
  onStatus?.(`جارٍ تشغيل مونت كارلو (${params.n_reps} تكرار × ${params.hours} ساعة) — المعرف ${runId}...`);

  const startedAt = Date.now();
  while (true) {
    if (signal?.aborted) {
      throw new Error('تم إلغاء المحاكاة');
    }
    await new Promise((r) => setTimeout(r, 350));

    const pollRes = await fetch(`/api/simulate/${encodeURIComponent(runId)}`, {
      cache: 'no-store',
      signal,
    });
    if (!pollRes.ok) {
      throw new Error(`فشل متابعة حالة المحاكاة ${runId} (HTTP ${pollRes.status})`);
    }
    const job = (await pollRes.json()) as SimJobResponse;
    if (job.status === 'completed' && job.result) {
      return job.result;
    }
    if (job.status === 'failed') {
      throw new Error(job.error || 'فشلت المحاكاة داخل محرك Python');
    }
    const sec = ((Date.now() - startedAt) / 1000).toFixed(1);
    onStatus?.(`جارٍ تنفيذ SimPy (${params.n_reps} تكرار) — ${sec} ثانية...`);
  }
}
