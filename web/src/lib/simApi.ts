import type { CustomSimulationRun, SimulationInputParams } from '../store/useView';
import { assetUrl } from './baseUrl';

declare const __LIVE_SIM_API__: boolean | undefined;

/**
 * True only when running against the local Vite/Python backend (or explicit VITE_ENABLE_LIVE_API=true).
 * In static production builds (e.g. Surge), this is false so the UI never fires failing /api/simulate calls.
 */
export const LIVE_SIM_AVAILABLE: boolean =
  typeof __LIVE_SIM_API__ !== 'undefined' ? Boolean(__LIVE_SIM_API__) : false;

export const STATIC_MODE_NOTE_AR =
  'النسخة الاستضافية الثابتة (Static): التشغيل المخصص الحي يتطلب النسخة المحلية مع محرك Python/SimPy؛ جميع السيناريوهات الجاهزة والنتائج المحسوبة مسبقاً (بما فيها كسر 13 ديسمبر) تعمل بالكامل.';

export interface SimJobResponse {
  runId: string;
  status: 'running' | 'completed' | 'failed';
  result?: CustomSimulationRun;
  error?: string;
}

/**
 * Load the precomputed 13 December 500 mm break replay from `/data/break_13dec.json`
 * for static hosting (Surge) without invoking `/api/simulate`. Clearly labelled as precomputed.
 */
export async function loadPrecomputedBreak13DecRun(): Promise<CustomSimulationRun> {
  const res = await fetch(assetUrl('data/break_13dec.json'), { cache: 'no-cache' });
  if (!res.ok) {
    throw new Error(`تعذّر تحميل ملف نتائج كسر 13 ديسمبر المحسوبة مسبقاً (HTTP ${res.status})`);
  }
  const bundle = (await res.json()) as {
    generated_at: string;
    primary: {
      generated_at: string;
      inputs: { start_hour: number; demand_multiplier: number; n_repair_crews: number; seed: number };
      summary: { total_unmet_m3: number; net_unmet_after_agents_m3: number };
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
  };
  const p = bundle.primary;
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
    cur.short_m3_mean = Number((cur.short_m3_mean + a.unmet_m3).toFixed(2));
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
    run_id: 'precomputed-13dec',
    generated_at: p.generated_at,
    elapsed_s: 0,
    model_version: 'epanet-pdd-13dec-precomputed',
    design_version: 'v27',
    inputs: {
      preset: 'break_13dec',
      start_hour: p.inputs.start_hour,
      demand_multiplier: p.inputs.demand_multiplier,
      population: 85344,
      pop_scale: 1,
      break_scale: 1,
      n_repair_crews: p.inputs.n_repair_crews,
      break_repair_mean_h: 12,
      n_reps: 1,
      seed: p.inputs.seed,
      hours: 24,
      warmup: 0,
      lost_pump_group: null,
      dma01_on_rh: false,
      power_outage: false,
      disable: ['random_breaks'],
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
 * Submit a custom SimPy simulation job to `/api/simulate` and poll until completion.
 * Runs asynchronously on the backend Python simulation engine (`simulation/run_custom.py`).
 */
export async function runCustomSimulationJob(
  params: SimulationInputParams,
  onStatus?: (statusText: string) => void,
  signal?: AbortSignal,
): Promise<CustomSimulationRun> {
  if (!LIVE_SIM_AVAILABLE) {
    throw new Error(STATIC_MODE_NOTE_AR);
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
