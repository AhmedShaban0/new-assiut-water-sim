import React, { useEffect, useMemo, useState } from 'react';
import { useShallow } from 'zustand/react/shallow';
import type { LoadedDataset } from '../data/types';
import { assetUrl } from '../lib/baseUrl';
import { downloadCsvFile } from '../lib/csvExport';
import { fmtInt, fmtNum } from '../lib/format';
import { LIVE_SIM_AVAILABLE, STATIC_MODE_NOTE_AR, runCustomSimulationJob } from '../lib/simApi';
import { DEFAULT_SIM_PARAMS, useView } from '../store/useView';

export interface Break13DecAffectedArea {
  id: string;
  name_ar: string;
  hayy: string;
  zone: number;
  feeder: string;
  trunk: string;
  is_direct_m500_tap: boolean;
  impact_category?: 'complete_outage' | 'low_pressure';
  impact_label_ar?: string;
  pop: number;
  shortage_hours: number;
  unmet_m3: number;
  baseline_unmet_m3: number;
  delta_unmet_m3: number;
  min_pressure_bar: number;
  baseline_min_pressure_bar: number;
  max_pressure_drop_bar: number;
  recovery_hours_after_restore: number;
  pressure_break_bar: number[];
  pressure_baseline_bar: number[];
  flow_break_ls: number[];
  flow_baseline_ls: number[];
  demand_req_ls: number[];
}

export interface Break13DecTankTrace {
  cap_m3: number;
  break_m3: number[];
  baseline_m3: number[];
  break_pct: number[];
  baseline_pct: number[];
  min_break_m3: number;
  min_baseline_m3: number;
  max_drawdown_vs_baseline_m3: number;
}

export interface Break13DecReport {
  scenario_id: string;
  name_ar: string;
  name_en: string;
  event_type: string;
  epanet_coupled: boolean;
  generated_at: string;
  inputs: {
    start_hour: number;
    break_duration_h: number;
    recovery_hours: number;
    demand_multiplier: number;
    n_repair_crews: number;
    enable_agents: boolean;
    n_tankers: number;
    seed: number;
  };
  break_location: {
    node_id: string;
    segments: string[];
    lat: number;
    lon: number;
    elev_m: number;
    direct_m500_areas_computed: string[];
  };
  summary: {
    total_demand_24h_m3: number;
    total_unmet_m3: number;
    baseline_unmet_m3: number;
    break_cost_unmet_m3: number;
    agent_hh_buffered_m3: number;
    agent_tanker_delivered_m3: number;
    net_unmet_after_agents_m3: number;
    affected_area_count: number;
    total_shortage_area_hours: number;
    time_to_full_recovery_h: number;
    trn_init_m3: number;
    trn_min_break_m3: number;
    trn_min_baseline_m3: number;
    trn_extra_drawdown_m3: number;
  };
  simpy_operations: {
    n_repair_crews_available: number;
    crews_assigned: number;
    enable_agents: boolean;
    n_tankers: number;
  };
  timeline: {
    hours: number[];
    clock_labels: string[];
    net_demand_ls: number[];
    net_supply_break_ls: number[];
    net_supply_baseline_ls: number[];
    net_unmet_break_m3: number[];
    tanks: Record<'T-RN' | 'T-RH' | 'T-Z1', Break13DecTankTrace>;
  };
  affected_areas: Break13DecAffectedArea[];
  hayy_impact_summary?: {
    hayy: string;
    total_areas_in_hayy: number;
    affected_count: number;
    complete_outage_count: number;
    low_pressure_count: number;
    unmet_m3: number;
    min_pressure_bar: number;
    max_pressure_drop_bar: number;
  }[];
  excluded_private_storage?: {
    id: string;
    name_ar: string;
    hayy: string;
    reason_ar: string;
    min_pressure_bar: number;
    unmet_m3: number;
  }[];
  assumptions: {
    documented_facts: {
      event_date: string;
      node_id: string;
      segments_isolated: string[];
      start_hour_default: number;
      duration_hours: number;
      recovery_window_hours: number;
      location_note: string;
    };
    unpublished_or_assumed: {
      break_cause: string;
      repair_crew_assignment: string;
      repair_phase_split_h: {
        isolation_h: number;
        excavation_and_repair_h: number;
        refill_and_repressurisation_h: number;
        total_h: number;
        basis: string;
      };
      hydraulics: {
        engine: string;
        roughness_c: number;
        required_pressure_m: number;
        minimum_pressure_m: number;
        direct_m500_tap_dn_mm: number;
      };
    };
  };
}

export interface Break13DecBundle {
  scenario_id: string;
  name_ar: string;
  name_en: string;
  generated_at: string;
  primary: Break13DecReport;
  start_hour_variants: Record<
    string,
    {
      start_hour: number;
      window_label: string;
      summary: Break13DecReport['summary'];
      trn_trace: Break13DecTankTrace;
      affected_area_count: number;
    }
  >;
}

function polylinePath(vals: number[], maxVal: number, width = 560, height = 135): string {
  if (vals.length === 0) return '';
  const denom = Math.max(1e-6, maxVal);
  return vals
    .map((v, i) => {
      const x = (i / Math.max(1, vals.length - 1)) * width;
      const y = height - (Math.max(0, v) / denom) * (height - 12) - 4;
      return `${i === 0 ? 'M' : 'L'} ${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(' ');
}

export const Break13DecPanel: React.FC<{ data: LoadedDataset }> = ({ data }) => {
  const {
    setActiveTab,
    setCustomRun,
    setReplayHour,
    setReplayPlaying,
    flyToLatLon,
    layers,
    toggleLayer,
    setFocusAreaId,
  } = useView(
    useShallow((s) => ({
      setActiveTab: s.setActiveTab,
      setCustomRun: s.setCustomRun,
      setReplayHour: s.setReplayHour,
      setReplayPlaying: s.setReplayPlaying,
      flyToLatLon: s.flyToLatLon,
      layers: s.layers,
      toggleLayer: s.toggleLayer,
      setFocusAreaId: s.setFocusAreaId,
    })),
  );

  const [bundle, setBundle] = useState<Break13DecBundle | null>(null);
  const [liveReport, setLiveReport] = useState<Break13DecReport | null>(null);
  const [loadErr, setLoadErr] = useState<string | null>(null);

  // Interactive replay parameters
  const [startHour, setStartHour] = useState<number>(9);
  const [demandMult, setDemandMult] = useState<number>(1.0);
  const [nCrews, setNCrews] = useState<number>(2);
  const [enableAgents, setEnableAgents] = useState<boolean>(false);
  const [nTankers, setNTankers] = useState<number>(4);
  const [busy, setBusy] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [runErr, setRunErr] = useState<string | null>(null);
  const [selectedAreaId, setSelectedAreaId] = useState<string>('AREA-28');

  useEffect(() => {
    let alive = true;
    fetch(assetUrl('data/break_13dec.json'))
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((j: Break13DecBundle) => {
        if (!alive) return;
        setBundle(j);
        if (j.primary?.affected_areas?.[0]) {
          setSelectedAreaId(j.primary.affected_areas[0].id);
        }
      })
      .catch((e) => {
        if (alive) setLoadErr(e instanceof Error ? e.message : String(e));
      });
    return () => {
      alive = false;
    };
  }, []);

  const report = liveReport ?? bundle?.primary ?? null;

  const selectedArea = useMemo(() => {
    if (!report) return null;
    return report.affected_areas.find((a) => a.id === selectedAreaId) ?? report.affected_areas[0] ?? null;
  }, [report, selectedAreaId]);

  const handleRunLive = async () => {
    setBusy(true);
    setRunErr(null);
    setStatusMsg('جاري تشغيل محاكاة EPANET PDD + SimPy لكسر 13 ديسمبر...');
    try {
      const res = await runCustomSimulationJob(
        {
          ...DEFAULT_SIM_PARAMS,
          preset: 'break_13dec',
          start_hour: startHour,
          demand_multiplier: demandMult,
          population: Math.round(data.results.design_p.pop * demandMult),
          n_repair_crews: nCrews,
          enable_agents: enableAgents,
          n_tankers: enableAgents ? nTankers : 0,
          n_reps: 1,
          hours: 24,
          warmup: 0,
        },
        setStatusMsg,
      );
      if (res.break_13dec) {
        const rep13 = res.break_13dec as unknown as Break13DecReport;
        setLiveReport(rep13);
        if (rep13.affected_areas[0]) setSelectedAreaId(rep13.affected_areas[0].id);
      }
      setCustomRun(res);
      setStatusMsg(`اكتمل التشغيل (${res.run_id}) خلال ${res.elapsed_s} ثانية`);
    } catch (e) {
      setRunErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const handleShowOnMap = (areaId?: string) => {
    setActiveTab('operations');
    if (!layers.shortageOverlay) toggleLayer('shortageOverlay');
    setReplayHour(0);
    setReplayPlaying(true);
    if (areaId) {
      const real = data.areas.find((a) => a.id === areaId);
      if (real) {
        setFocusAreaId(real.id);
        flyToLatLon(real.lat, real.lon, 15.2);
        return;
      }
    }
    if (report) {
      flyToLatLon(report.break_location.lat, report.break_location.lon, 15.5);
    }
  };

  const exportAffectedCsv = () => {
    if (!report) return;
    downloadCsvFile(
      `break_13dec_start${String(report.inputs.start_hour).padStart(2, '0')}h_affected_areas.csv`,
      [
        'area_id',
        'name_ar',
        'hayy',
        'zone',
        'feeder',
        'trunk',
        'direct_m500_tap',
        'pop',
        'shortage_hours',
        'unmet_m3',
        'baseline_unmet_m3',
        'break_cost_m3',
        'min_pressure_bar',
        'baseline_min_pressure_bar',
        'max_pressure_drop_bar',
        'recovery_hours_after_restore',
      ],
      report.affected_areas.map((a) => [
        a.id,
        a.name_ar,
        a.hayy,
        a.zone,
        a.feeder,
        a.trunk,
        a.is_direct_m500_tap ? 'yes' : 'no',
        a.pop,
        a.shortage_hours,
        a.unmet_m3,
        a.baseline_unmet_m3,
        a.delta_unmet_m3,
        a.min_pressure_bar,
        a.baseline_min_pressure_bar,
        a.max_pressure_drop_bar,
        a.recovery_hours_after_restore,
      ]),
    );
  };

  if (loadErr) {
    return (
      <div className="rounded-lg border border-rose-500/40 bg-rose-950/30 p-4 text-sm text-rose-200">
        تعذر تحميل ملف نتائج كسر 13 ديسمبر (`/data/break_13dec.json`): {loadErr}
      </div>
    );
  }

  if (!report) {
    return <div className="p-6 text-sm text-slate-400">جاري تحميل بيانات محاكاة كسر 13 ديسمبر...</div>;
  }

  const s = report.summary;
  const trn = report.timeline.tanks['T-RN'];
  const trh = report.timeline.tanks['T-RH'];
  const tz1 = report.timeline.tanks['T-Z1'];
  const maxP = selectedArea
    ? Math.max(2.0, ...selectedArea.pressure_baseline_bar, ...selectedArea.pressure_break_bar)
    : 5.0;
  const maxQ = selectedArea
    ? Math.max(1.0, ...selectedArea.demand_req_ls, ...selectedArea.flow_baseline_ls, ...selectedArea.flow_break_ls)
    : 10.0;

  return (
    <div className="space-y-4">
      {/* Header & Honest Provenance Banner */}
      <div className="rounded-lg border border-rose-500/40 bg-[#121824] p-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded bg-rose-500/20 px-2 py-0.5 text-[0.72rem] font-semibold text-rose-300">
                إعادة تمثيل تاريخية حتمية · EPANET 2.2 PDD + SimPy
              </span>
              <span dir="ltr" className="font-mono-num rounded bg-sky-500/15 px-2 py-0.5 text-[0.72rem] text-sky-300">
                Node: {report.break_location.node_id} ({report.break_location.lat.toFixed(5)}, {report.break_location.lon.toFixed(5)})
              </span>
            </div>
            <h2 className="mt-1.5 text-lg font-bold text-slate-100">{report.name_ar}</h2>
            <p className="text-xs text-slate-400">
              {report.name_en} — {report.inputs.break_duration_h} h isolation + {report.inputs.recovery_hours} h hydraulic recovery (no random breaks; 12 h extended-outage sensitivity also computed)
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => handleShowOnMap()}
              className="cursor-pointer rounded border border-rose-500/50 bg-rose-500/15 px-3 py-1.5 text-xs font-semibold text-rose-200 hover:bg-rose-500/25"
            >
              عرض موقع الكسر على الخريطة (BREAK-13DEC)
            </button>
            <button
              type="button"
              onClick={exportAffectedCsv}
              className="cursor-pointer rounded border border-slate-600 bg-slate-800 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:bg-slate-700"
            >
              تصدير CSV للمناطق المتضررة
            </button>
          </div>
        </div>

        <div className="mt-3 grid gap-2 rounded border border-amber-500/30 bg-amber-950/20 p-3 text-[0.76rem] text-amber-100 md:grid-cols-2">
          <div>
            <div className="font-semibold text-amber-300">حقائق موثقة في سجلات المشروع (Documented Facts):</div>
            <ul className="mt-1 list-disc space-y-0.5 pr-4 text-slate-300">
              <li>التاريخ والخط: 13 ديسمبر — خط ناقل 500 مم (`M5-01` طول 3,090 م و `M5-02` طول 5,245 م) عند `BREAK-13DEC` على الطريق الدائري جنوب الجامعة الأهلية وشرق جامعة سفنكس.</li>
              <li>المدة الموثّقة للإصلاح (خطة المشروع): 4–5 ساعات (مُنمذَجة 5 ساعات من 09:00 إلى 14:00؛ وسيناريو 12 ساعة مُدرَج كاختبار حساسية منفصل).</li>
              <li>الوصلات المباشرة المحسوبة من ملف التصميم: {report.break_location.direct_m500_areas_computed.join(', ')}.</li>
            </ul>
          </div>
          <div>
            <div className="font-semibold text-amber-300">افتراضات مُعلَنة غير منشورة (Declared Assumptions):</div>
            <ul className="mt-1 list-disc space-y-0.5 pr-4 text-slate-300">
              <li>سبب الكسر وساعة البداية الدقيقة: غير منشورة في السجلات (09:00 افتراض مُعلَن مع اختبار حساسية لـ 02:00 و 18:00 ومدة 12 ساعة).</li>
              <li>تقسيم مدة الإصلاح ({report.inputs.break_duration_h} س، فرقة واحدة): عزل + حفر وإصلاح + ملء وإعادة ضغط ضمن النافذة المحددة.</li>
              <li>الهيدروليكا: WNTR/EPANET 2.2 PDD (`C=130`, ضغط مطلوب `15 m`, حد أدنى `0 m`).</li>
            </ul>
          </div>
        </div>
      </div>

      {/* Interactive Replay Controls */}
      <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3">
        <div className="flex flex-wrap items-end gap-3 text-xs">
          <div>
            <label className="block text-[0.7rem] text-slate-400">ساعة بداية الكسر (Start Hour)</label>
            <select
              value={startHour}
              onChange={(e) => setStartHour(Number(e.target.value))}
              className="mt-1 rounded border border-slate-700 bg-[#0B1120] px-2.5 py-1.5 text-slate-100"
            >
              <option value={9}>09:00 — الافتراضي الموثّق (5 ساعات: 09:00 → 14:00)</option>
              <option value={2}>02:00 — سيناريو حساسية ليلي (5 ساعات: 02:00 → 07:00)</option>
              <option value={18}>18:00 — سيناريو حساسية مسائي (5 ساعات: 18:00 → 23:00)</option>
              <option value={12}>12:00 — ذروة الظهيرة (5 ساعات: 12:00 → 17:00)</option>
            </select>
          </div>
          <div>
            <label className="block text-[0.7rem] text-slate-400">معامل الطلب (Demand ×)</label>
            <input
              type="number"
              step={0.1}
              min={0.5}
              max={2.0}
              value={demandMult}
              onChange={(e) => setDemandMult(Number(e.target.value))}
              className="font-mono-num mt-1 w-20 rounded border border-slate-700 bg-[#0B1120] px-2 py-1.5 text-slate-100"
            />
          </div>
          <div>
            <label className="block text-[0.7rem] text-slate-400">فرق الإصلاح</label>
            <input
              type="number"
              min={1}
              max={6}
              value={nCrews}
              onChange={(e) => setNCrews(Number(e.target.value))}
              className="font-mono-num mt-1 w-16 rounded border border-slate-700 bg-[#0B1120] px-2 py-1.5 text-slate-100"
            />
          </div>
          <label className="flex cursor-pointer items-center gap-1.5 pb-1.5 text-slate-200">
            <input
              type="checkbox"
              checked={enableAgents}
              onChange={(e) => setEnableAgents(e.target.checked)}
              className="accent-sky-500"
            />
            <span>تفعيل خزانات المنازل وعربات المياه</span>
          </label>
          {enableAgents && (
            <div>
              <label className="block text-[0.7rem] text-slate-400">عدد العربات</label>
              <input
                type="number"
                min={0}
                max={12}
                value={nTankers}
                onChange={(e) => setNTankers(Number(e.target.value))}
                className="font-mono-num mt-1 w-16 rounded border border-slate-700 bg-[#0B1120] px-2 py-1.5 text-slate-100"
              />
            </div>
          )}
          <button
            type="button"
            disabled={busy || !LIVE_SIM_AVAILABLE}
            title={!LIVE_SIM_AVAILABLE ? STATIC_MODE_NOTE_AR : undefined}
            onClick={handleRunLive}
            className="cursor-pointer rounded bg-sky-600 px-3.5 py-1.5 font-semibold text-white hover:bg-sky-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {busy ? 'جارٍ حل EPANET + SimPy...' : LIVE_SIM_AVAILABLE ? 'تشغيل المحاكاة الحية' : 'التشغيل المخصص (محلي فقط)'}
          </button>
          {liveReport && (
            <button
              type="button"
              onClick={() => setLiveReport(null)}
              className="cursor-pointer rounded border border-slate-700 px-2.5 py-1.5 text-slate-300 hover:bg-slate-800"
            >
              استعادة 09:00 الموثّق
            </button>
          )}
        </div>
        {!LIVE_SIM_AVAILABLE && (
          <div className="mt-2 rounded border border-amber-500/35 bg-amber-950/25 px-2.5 py-1.5 text-[0.72rem] text-amber-200">
            {STATIC_MODE_NOTE_AR}
          </div>
        )}
        {statusMsg && <div className="mt-2 text-[0.74rem] text-sky-300">{statusMsg}</div>}
        {runErr && <div className="mt-2 text-[0.74rem] text-rose-300">{runErr}</div>}
      </div>

      {/* Per-Hayy Field-Validated Impact Summary (Hayy 3 Outage, Hayy 2 Low Pressure, Sphinx Private Tanks) */}
      {(report.hayy_impact_summary?.length || report.excluded_private_storage?.length) && (
        <div className="grid gap-3 md:grid-cols-3">
          {report.hayy_impact_summary?.slice(0, 2).map((h) => (
            <div
              key={h.hayy}
              className={`rounded-lg border p-3 ${
                h.complete_outage_count === h.total_areas_in_hayy
                  ? 'border-rose-500/45 bg-rose-950/20'
                  : 'border-amber-500/40 bg-amber-950/20'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-slate-100">{h.hayy}</span>
                <span
                  className={`rounded px-1.5 py-0.5 text-[0.65rem] font-semibold ${
                    h.complete_outage_count === h.total_areas_in_hayy
                      ? 'bg-rose-500/25 text-rose-200'
                      : 'bg-amber-500/25 text-amber-200'
                  }`}
                >
                  {h.complete_outage_count === h.total_areas_in_hayy
                    ? `انقطاع كامل (${h.complete_outage_count}/${h.total_areas_in_hayy})`
                    : `ضعف ضغوط (${h.low_pressure_count}) وانقطاع (${h.complete_outage_count})`}
                </span>
              </div>
              <div dir="ltr" className="font-mono-num mt-1.5 text-xs text-slate-300">
                Unmet: {fmtNum(h.unmet_m3, 1)} m³ · Min P: {fmtNum(h.min_pressure_bar, 2)} bar · Max ΔP: -{fmtNum(h.max_pressure_drop_bar, 2)} bar
              </div>
            </div>
          ))}
          {report.excluded_private_storage?.map((ex) => (
            <div key={ex.id} className="rounded-lg border border-emerald-500/35 bg-emerald-950/20 p-3">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-emerald-200">{ex.name_ar}</span>
                <span className="rounded bg-emerald-500/20 px-1.5 py-0.5 text-[0.65rem] font-semibold text-emerald-300">
                  غير متضررة (خزانات خاصة)
                </span>
              </div>
              <div className="mt-1.5 text-[0.72rem] text-slate-300">
                {ex.reason_ar} · ضغط الشبكة {fmtNum(ex.min_pressure_bar, 2)} bar
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Break vs Baseline Side-by-Side KPI Cards (Same 24h Window & Seed) */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
        <div className="rounded-lg border border-rose-500/35 bg-[#121824] p-3">
          <div className="text-[0.7rem] text-slate-400">تكلفة الكسر (عجز إضافي)</div>
          <div dir="ltr" className="font-mono-num mt-1 text-xl font-bold text-rose-400">
            +{fmtNum(s.break_cost_unmet_m3, 1)} m³
          </div>
          <div className="mt-0.5 text-[0.68rem] text-slate-400">
            الكسر {fmtNum(s.total_unmet_m3, 1)} مقابل الأساس {fmtNum(s.baseline_unmet_m3, 1)} m³
          </div>
        </div>
        <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3">
          <div className="text-[0.7rem] text-slate-400">إجمالي منطقة-ساعة عجز</div>
          <div dir="ltr" className="font-mono-num mt-1 text-xl font-bold text-amber-300">
            {fmtInt(s.total_shortage_area_hours)} area·h
          </div>
          <div className="mt-0.5 text-[0.68rem] text-slate-400">
            {fmtInt(s.affected_area_count)} منطقة متأثرة (محسوبة من EPANET)
          </div>
        </div>
        <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3">
          <div className="text-[0.7rem] text-slate-400">أدنى منسوب خزان الدائري (T-RN)</div>
          <div dir="ltr" className="font-mono-num mt-1 text-xl font-bold text-sky-300">
            {fmtNum(s.trn_min_break_m3, 0)} m³
          </div>
          <div className="mt-0.5 text-[0.68rem] text-slate-400">
            الأساس {fmtNum(s.trn_min_baseline_m3, 0)} m³ · هبوط إضافي {fmtNum(s.trn_extra_drawdown_m3, 0)} m³
          </div>
        </div>
        <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3">
          <div className="text-[0.7rem] text-slate-400">زمن التعافي الكامل للضغط</div>
          <div dir="ltr" className="font-mono-num mt-1 text-xl font-bold text-emerald-300">
            {fmtInt(s.time_to_full_recovery_h)} h
          </div>
          <div className="mt-0.5 text-[0.68rem] text-slate-400">بعد إعادة فتح M5-01/M5-02 عند ساعة 12</div>
        </div>
        <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3">
          <div className="text-[0.7rem] text-slate-400">تخفيف العربات وخزانات المنازل</div>
          <div dir="ltr" className="font-mono-num mt-1 text-xl font-bold text-violet-300">
            {fmtNum(s.agent_hh_buffered_m3 + s.agent_tanker_delivered_m3, 1)} m³
          </div>
          <div className="mt-0.5 text-[0.68rem] text-slate-400">
            صافي غير مخدوم: {fmtNum(s.net_unmet_after_agents_m3, 1)} m³
          </div>
        </div>
      </div>

      {/* Dual SVG Charts: Tank Level Traces + Per-Area Pressure/Flow */}
      <div className="grid gap-4 lg:grid-cols-2">
        {/* Tank Level Trace */}
        <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3.5">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-100">مناسيب الخزانات خلال 24 ساعة (T-RN الدائري مقابل الأساس)</h3>
            <span dir="ltr" className="font-mono-num text-[0.7rem] text-slate-400">m³ (0–3,000)</span>
          </div>
          <svg viewBox="0 0 560 145" className="mt-2 h-40 w-full overflow-visible">
            {/* Shaded 12h break window */}
            <rect x="0" y="0" width="280" height="135" fill="rgba(244,63,94,0.10)" />
            <line x1="280" y1="0" x2="280" y2="135" stroke="#F43F5E" strokeDasharray="4 3" strokeWidth="1.2" />
            <text x="6" y="13" fill="#FDA4AF" fontSize="10">فترة العزل (0–12h)</text>
            <text x="286" y="13" fill="#6EE7B7" fontSize="10">فترة التعافي (12–24h)</text>
            {/* Baseline T-RN dashed */}
            <path d={polylinePath(trn.baseline_m3, 3000)} fill="none" stroke="#38BDF8" strokeWidth="1.6" strokeDasharray="5 3" opacity="0.7" />
            {/* Break T-RN solid */}
            <path d={polylinePath(trn.break_m3, 3000)} fill="none" stroke="#F43F5E" strokeWidth="2.4" />
            {/* T-RH and T-Z1 */}
            <path d={polylinePath(trh.break_m3, 3000)} fill="none" stroke="#F59E0B" strokeWidth="1.4" opacity="0.8" />
            <path d={polylinePath(tz1.break_m3, 3000)} fill="none" stroke="#10B981" strokeWidth="1.4" opacity="0.8" />
          </svg>
          <div className="mt-1 flex flex-wrap gap-3 text-[0.7rem] text-slate-300">
            <span className="flex items-center gap-1"><span className="inline-block h-2 w-3 bg-rose-500" /> T-RN (كسر 13 ديسمبر)</span>
            <span className="flex items-center gap-1"><span className="inline-block h-0.5 w-3 border-t-2 border-dashed border-sky-400" /> T-RN (الأساس)</span>
            <span className="flex items-center gap-1"><span className="inline-block h-2 w-3 bg-amber-500" /> T-RH</span>
            <span className="flex items-center gap-1"><span className="inline-block h-2 w-3 bg-emerald-500" /> T-Z1</span>
          </div>
        </div>

        {/* Selected Affected Area Pressure & Flow Timeline */}
        <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-slate-100">الضغط والتدفق للمنطقة المتضررة (24 ساعة)</h3>
            <select
              value={selectedArea?.id ?? ''}
              onChange={(e) => setSelectedAreaId(e.target.value)}
              className="max-w-[230px] rounded border border-slate-700 bg-[#0B1120] px-2 py-1 text-xs text-slate-100"
            >
              {report.affected_areas.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.name_ar} ({fmtNum(a.unmet_m3, 0)} m³)
                </option>
              ))}
            </select>
          </div>
          {selectedArea && (
            <>
              <svg viewBox="0 0 560 145" className="mt-2 h-40 w-full overflow-visible">
                <rect x="0" y="0" width="280" height="135" fill="rgba(244,63,94,0.10)" />
                <line x1="280" y1="0" x2="280" y2="135" stroke="#F43F5E" strokeDasharray="4 3" strokeWidth="1.2" />
                <path d={polylinePath(selectedArea.pressure_baseline_bar, maxP)} fill="none" stroke="#38BDF8" strokeWidth="1.5" strokeDasharray="4 3" opacity="0.7" />
                <path d={polylinePath(selectedArea.pressure_break_bar, maxP)} fill="none" stroke="#F43F5E" strokeWidth="2.3" />
                <path d={polylinePath(selectedArea.flow_break_ls, maxQ)} fill="none" stroke="#10B981" strokeWidth="1.8" />
              </svg>
              <div className="mt-1 flex flex-wrap justify-between gap-2 text-[0.7rem] text-slate-300">
                <div className="flex gap-3">
                  <span className="text-rose-400">― الضغط أثناء الكسر (bar)</span>
                  <span className="text-sky-400">--- ضغط الأساس (bar)</span>
                  <span className="text-emerald-400">― التدفق المُسلَّم (L/s)</span>
                </div>
                <span dir="ltr" className="font-mono-num text-slate-400">
                  Min P: {fmtNum(selectedArea.min_pressure_bar, 2)} bar (base {fmtNum(selectedArea.baseline_min_pressure_bar, 2)})
                </span>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Start-Hour Sensitivity Variants Table (02:00 vs 09:00 vs 18:00) */}
      {bundle && (
        <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3.5">
          <h3 className="text-sm font-semibold text-slate-100">حساسية توقيت بداية الكسر (02:00 مقابل 09:00 الموثّق مقابل 18:00)</h3>
          <div className="mt-2 overflow-x-auto">
            <table className="w-full text-right text-xs">
              <thead className="border-b border-slate-700 text-[0.7rem] text-slate-400">
                <tr>
                  <th className="py-1.5">بداية الكسر</th>
                  <th className="py-1.5">النافذة الزمنية (24 ساعة)</th>
                  <th className="py-1.5">العجز الكلي (m³)</th>
                  <th className="py-1.5">تكلفة الكسر (+m³)</th>
                  <th className="py-1.5">منطقة-ساعة عجز</th>
                  <th className="py-1.5">أدنى T-RN (m³)</th>
                  <th className="py-1.5">التعافي (h)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/80">
                {Object.entries(bundle.start_hour_variants).map(([k, v]) => (
                  <tr key={k} className={k === '09:00' ? 'bg-rose-950/20 font-semibold text-slate-100' : 'text-slate-300'}>
                    <td dir="ltr" className="font-mono-num py-1.5">{k}</td>
                    <td dir="ltr" className="font-mono-num py-1.5 text-[0.72rem]">{v.window_label}</td>
                    <td dir="ltr" className="font-mono-num py-1.5 text-rose-300">{fmtNum(v.summary.total_unmet_m3, 1)}</td>
                    <td dir="ltr" className="font-mono-num py-1.5">+{fmtNum(v.summary.break_cost_unmet_m3, 1)}</td>
                    <td dir="ltr" className="font-mono-num py-1.5">{fmtInt(v.summary.total_shortage_area_hours)}</td>
                    <td dir="ltr" className="font-mono-num py-1.5 text-sky-300">{fmtNum(v.summary.trn_min_break_m3, 1)}</td>
                    <td dir="ltr" className="font-mono-num py-1.5 text-emerald-300">{fmtInt(v.summary.time_to_full_recovery_h)} h</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Computed Affected Areas Table */}
      <div className="rounded-lg border border-[#262D3B] bg-[#121824] p-3.5">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-100">
            المناطق المتضررة المحسوبة من الشبكة ({report.affected_areas.length} منطقة)
          </h3>
          <span className="text-[0.7rem] text-slate-400">مرتّبة حسب الحجم غير المخدوم (m³)</span>
        </div>
        <div className="mt-2 max-h-[340px] overflow-auto">
          <table className="w-full text-right text-xs">
            <thead className="sticky top-0 border-b border-slate-700 bg-[#121824] text-[0.7rem] text-slate-400">
              <tr>
                <th className="py-1.5">المنطقة</th>
                <th className="py-1.5">الحي</th>
                <th className="py-1.5">التغذية</th>
                <th className="py-1.5">ساعات العجز</th>
                <th className="py-1.5">العجز (m³)</th>
                <th className="py-1.5">أدنى ضغط (bar)</th>
                <th className="py-1.5">ضغط الأساس</th>
                <th className="py-1.5">خريطة</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {report.affected_areas.map((a) => (
                <tr
                  key={a.id}
                  onClick={() => setSelectedAreaId(a.id)}
                  className={`cursor-pointer hover:bg-slate-800/40 ${selectedArea?.id === a.id ? 'bg-sky-950/30' : ''}`}
                >
                  <td className="py-1.5 font-medium text-slate-100">
                    {a.name_ar}
                    {a.impact_label_ar && (
                      <span
                        className={`mr-1.5 rounded px-1.5 py-0.5 text-[0.62rem] font-semibold ${
                          a.impact_category === 'complete_outage'
                            ? 'bg-rose-500/20 text-rose-300'
                            : 'bg-amber-500/20 text-amber-300'
                        }`}
                      >
                        {a.impact_label_ar}
                      </span>
                    )}
                    {a.is_direct_m500_tap && (
                      <span className="mr-1 rounded bg-sky-500/20 px-1.5 py-0.5 text-[0.62rem] text-sky-300">
                        وصلة مباشرة M500
                      </span>
                    )}
                  </td>
                  <td className="py-1.5 text-slate-400">{a.hayy}</td>
                  <td dir="ltr" className="font-mono-num py-1.5 text-slate-300">{a.feeder} · Z{a.zone}</td>
                  <td dir="ltr" className="font-mono-num py-1.5 text-amber-300">{a.shortage_hours} h</td>
                  <td dir="ltr" className="font-mono-num py-1.5 font-semibold text-rose-300">{fmtNum(a.unmet_m3, 1)}</td>
                  <td dir="ltr" className="font-mono-num py-1.5">{fmtNum(a.min_pressure_bar, 2)}</td>
                  <td dir="ltr" className="font-mono-num py-1.5 text-slate-400">{fmtNum(a.baseline_min_pressure_bar, 2)}</td>
                  <td className="py-1.5">
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleShowOnMap(a.id);
                      }}
                      className="cursor-pointer rounded border border-sky-500/40 px-2 py-0.5 text-[0.68rem] text-sky-300 hover:bg-sky-500/15"
                    >
                      عرض
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
