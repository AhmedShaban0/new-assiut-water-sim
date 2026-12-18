import React, { useEffect, useMemo, useState } from 'react';
import { useShallow } from 'zustand/react/shallow';
import type { LoadedDataset } from '../data/types';
import { METRICS } from '../data/metrics';
import { assetUrl } from '../lib/baseUrl';
import { downloadCsvFile } from '../lib/csvExport';
import { fmtInt, fmtNum, fmtPct } from '../lib/format';
import { LIVE_SIM_AVAILABLE, PYTHON_BACKEND_AVAILABLE, STATIC_MODE_NOTE_AR, runCustomSimulationJob } from '../lib/simApi';
import { DEFAULT_SIM_PARAMS, useView, type SimulationInputParams } from '../store/useView';
import { Break13DecPanel } from './Break13DecPanel';
import {
  IconActivity,
  IconAlertTriangle,
  IconCheckCircle,
  IconClock,
  IconDatabase,
  IconDownload,
  IconDroplet,
  IconFlask,
  IconGauge,
  IconGitCompare,
  IconLayoutDashboard,
  IconMapPin,
  IconPlay,
  IconShieldCheck,
  IconSliders,
  IconTrendingUp,
  IconTruck,
  IconWrench,
  IconZap,
} from '../components/ui/Icons';

interface StatBlock {
  n: number;
  mean: number;
  sd: number;
  se: number;
  ci95_low: number;
  ci95_high: number;
  median: number;
  min: number;
  max: number;
  p5: number;
  p25: number;
  p75: number;
  p95: number;
}

interface ExperimentRow {
  id: string;
  group: string;
  label: string;
  description: string;
  config: Record<string, unknown>;
  shortage_hours: StatBlock;
  shortage_m3: StatBlock;
  breaks: StatBlock;
  break_hours: StatBlock;
  pressure_violation_h: StatBlock;
  volumetric_reliability_pct: StatBlock;
  service_continuity_pct: StatBlock;
  rh_valve_cycles: StatBlock;
  pump_energy_mwh: StatBlock;
  mtbf_h: number;
  mttr_h: number;
  avg_wait_h: number;
  crew_utilization_pct: number;
  affected_areas_mean: number;
  raw_shortage_hours: number[];
  raw_shortage_m3: number[];
  raw_breaks: number[];
}

interface AreaRelRow {
  id: string;
  name_ar: string;
  hayy: string;
  feeder: string;
  zone: number;
  pop: number;
  short_hours_mean: number;
  short_m3_mean: number;
  pressure_hours_mean: number;
  min_operating_pressure: number;
  service_continuity_pct: number;
}

interface ExperimentsPayload {
  generated_at: string;
  model_version: string;
  design_version: string;
  runtime_s: number;
  experiments: ExperimentRow[];
  area_reliability_ranking: AreaRelRow[];
}

interface ValidationPayload {
  total_checks: number;
  passed: number;
  failed: number;
  all_passed: boolean;
  checks: {
    category: string;
    name: string;
    tested: string;
    expected: string;
    actual: string;
    status: string;
  }[];
}

interface DispatchPayload {
  n_reps: number;
  dispatch_baseline: {
    policy: string;
    shortage_hours_mean: number;
    shortage_m3_mean: number;
    avg_wait_h: number;
    avg_response_h: number;
    avg_repair_h: number;
    max_queue_len: number;
    crew_utilization_pct: number;
  }[];
  dispatch_stress_3x_1crew: {
    policy: string;
    shortage_hours_mean: number;
    shortage_m3_mean: number;
    avg_wait_h: number;
    avg_response_h: number;
    max_queue_len: number;
    crew_utilization_pct: number;
  }[];
  tanker_fleet_comparison: {
    n_tankers: number;
    shortage_hours_mean: number;
    shortage_m3_mean: number;
    tanker_delivered_m3_mean: number;
    hh_buffered_m3_mean: number;
  }[];
}

interface ControlPayload {
  n_reps: number;
  energy_basis: string;
  policies: {
    policy: string;
    shortage_hours_mean: number;
    shortage_hours_sd: number;
    shortage_m3_mean: number;
    pressure_violation_h_mean: number;
    rh_valve_cycles_yr: number;
    rn_valve_cycles_yr: number;
    z1_valve_cycles_yr: number;
    p05_starts_yr: number;
    prv_discrete_cycles_yr: number;
    tank_rh_min_mean: number;
    tank_z1_min_mean: number;
    pump_energy_mwh_yr: number;
  }[];
}

type DashSection =
  | 'overview'
  | 'break13dec'
  | 'charts'
  | 'areas'
  | 'control'
  | 'dispatch'
  | 'experiments'
  | 'compare'
  | 'runner'
  | 'validation';

const NAV_ITEMS: { id: DashSection; label: string; Icon: React.FC<{ size?: number; className?: string }> }[] = [
  { id: 'overview', label: 'نظرة عامة (KPIs)', Icon: IconLayoutDashboard },
  { id: 'break13dec', label: 'كسر 13 ديسمبر (500 مم)', Icon: IconAlertTriangle },
  { id: 'charts', label: 'منحنيات الشبكة', Icon: IconTrendingUp },
  { id: 'areas', label: 'الـ 61 منطقة', Icon: IconMapPin },
  { id: 'control', label: 'الخزانات والتحكم', Icon: IconSliders },
  { id: 'dispatch', label: 'الفرق والتنكات', Icon: IconTruck },
  { id: 'experiments', label: 'التجارب A–J', Icon: IconFlask },
  { id: 'compare', label: 'مقارنة السيناريوهات', Icon: IconGitCompare },
  { id: 'runner', label: 'تشغيل حي وسجل', Icon: IconPlay },
  { id: 'validation', label: 'التحقق والتصدير', Icon: IconShieldCheck },
];

interface DashboardWorkspaceProps {
  data: LoadedDataset;
}

export const DashboardWorkspace: React.FC<DashboardWorkspaceProps> = ({ data }) => {
  const {
    customRun,
    runHistory,
    setCustomRun,
    setActiveTab,
    selectAsset,
    setFocusAreaId,
    flyToLatLon,
  } = useView(
    useShallow((s) => ({
      customRun: s.customRun,
      runHistory: s.runHistory,
      setCustomRun: s.setCustomRun,
      setActiveTab: s.setActiveTab,
      selectAsset: s.selectAsset,
      setFocusAreaId: s.setFocusAreaId,
      flyToLatLon: s.flyToLatLon,
    })),
  );

  const [section, setSection] = useState<DashSection>('overview');
  const [expsData, setExpsData] = useState<ExperimentsPayload | null>(null);
  const [valData, setValData] = useState<ValidationPayload | null>(null);
  const [dispData, setDispData] = useState<DispatchPayload | null>(null);
  const [ctrlData, setCtrlData] = useState<ControlPayload | null>(null);
  const [loadingExt, setLoadingExt] = useState(true);
  const [expsErr, setExpsErr] = useState<string | null>(null);

  // Interactive controls state
  const [tsWindowH, setTsWindowH] = useState<number>(168);
  const [areaQuery, setAreaQuery] = useState('');
  const [areaSort, setAreaSort] = useState<'short_hours' | 'short_m3' | 'pop' | 'pressure'>('short_hours');
  const [selectedAreaId, setSelectedAreaId] = useState<string>('AREA-01');
  const [cmpA, setCmpA] = useState<string>('exp_A_baseline');
  const [cmpB, setCmpB] = useState<string>('exp_J_combined_ops');

  // Live runner form
  const [runForm, setRunForm] = useState<SimulationInputParams>({
    ...DEFAULT_SIM_PARAMS,
    population: data.results.design_p.pop,
    n_reps: 3,
    dispatch_policy: 'severity',
    control_policy: 'demand_aware',
    enable_agents: true,
    n_tankers: 4,
  });
  const [runBusy, setRunBusy] = useState(false);
  const [runStatus, setRunStatus] = useState('');
  const [runErr, setRunErr] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoadingExt(true);
    Promise.all([
      fetch(assetUrl('data/experiments.json')).then((r) => (r.ok ? r.json() : null)).catch(() => null),
      fetch(assetUrl('data/validation_report.json')).then((r) => (r.ok ? r.json() : null)).catch(() => null),
      fetch(assetUrl('data/dispatch_comparison.json')).then((r) => (r.ok ? r.json() : null)).catch(() => null),
      fetch(assetUrl('data/control_comparison.json')).then((r) => (r.ok ? r.json() : null)).catch(() => null),
    ]).then(([ex, va, di, ct]) => {
      if (cancelled) return;
      if (ex) {
        setExpsData(ex as ExperimentsPayload);
        setExpsErr(null);
      } else {
        setExpsErr('HTTP error or missing data/experiments.json');
      }
      if (va) setValData(va as ValidationPayload);
      if (di) setDispData(di as DispatchPayload);
      if (ct) setCtrlData(ct as ControlPayload);
      setLoadingExt(false);
    });
    return () => {
      cancelled = true;
    };
  }, []);

  const mc = customRun?.monte_carlo ?? data.results.monte_carlo;
  const ts = customRun?.timeseries ?? data.timeseries;
  const baseExp = expsData?.experiments.find((e) => e.id === 'exp_A_baseline') ?? null;

  // Derived real system KPIs
  const annualDemandM3 = useMemo(() => {
    const qAvg = data.areas.reduce((acc, a) => acc + a.q_avg, 0);
    return qAvg * 3.6 * 8760;
  }, [data.areas]);
  const unmetM3 = mc.shortage_m3.mean;
  const suppliedM3 = Math.max(0, annualDemandM3 - unmetM3);
  const volReliabilityPct = annualDemandM3 > 0 ? 100 * (suppliedM3 / annualDemandM3) : 100;
  const storageInstalled = useMemo(() => METRICS.storage_installed.compute(data), [data]);
  const storageActive = useMemo(() => METRICS.storage_in_balance.compute(data), [data]);
  const pumpAvailAvg = useMemo(() => {
    const keys = ['P-01', 'P-02', 'P-03', 'P-04', 'P-05'];
    const vals = keys.map((k) => mc.availability_sim[k] ?? 1);
    return vals.reduce((a, b) => a + b, 0) / vals.length;
  }, [mc.availability_sim]);

  const areaRows = useMemo<AreaRelRow[]>(() => {
    // Defect #37 & #38: never fabricate fake 63-area rows if experiments.json fails to load
    if (expsData?.area_reliability_ranking?.length) {
      return expsData.area_reliability_ranking;
    }
    return [];
  }, [expsData]);

  const worstOpPressure = useMemo<number | null>(() => {
    const vals = areaRows
      .filter((a) => a.pop > 0 && typeof a.min_operating_pressure === 'number' && Number.isFinite(a.min_operating_pressure))
      .map((a) => a.min_operating_pressure);
    return vals.length > 0 ? Math.min(...vals) : null;
  }, [areaRows]);

  const filteredAreas = useMemo(() => {
    const q = areaQuery.trim().toLowerCase();
    const list = q
      ? areaRows.filter(
          (a) =>
            a.name_ar.toLowerCase().includes(q) ||
            a.hayy.toLowerCase().includes(q) ||
            a.id.toLowerCase().includes(q) ||
            a.feeder.toLowerCase().includes(q),
        )
      : areaRows;
    return [...list].sort((a, b) => {
      if (areaSort === 'short_hours') return b.short_hours_mean - a.short_hours_mean;
      if (areaSort === 'short_m3') return b.short_m3_mean - a.short_m3_mean;
      if (areaSort === 'pop') return b.pop - a.pop;
      return a.min_operating_pressure - b.min_operating_pressure;
    });
  }, [areaRows, areaQuery, areaSort]);

  const selectedArea = useMemo(
    () => areaRows.find((a) => a.id === selectedAreaId) ?? areaRows[0] ?? null,
    [areaRows, selectedAreaId],
  );

  // Build downsampled SVG polyline points for timeseries charts
  const tsChart = useMemo(() => {
    if (!ts || ts.hourly.t.length < 2) return null;
    const len = Math.min(tsWindowH, ts.hourly.t.length);
    const step = Math.max(1, Math.floor(len / 120));
    const idxs: number[] = [];
    for (let i = 0; i < len; i += step) idxs.push(i);
    const demVals = idxs.map((i) => ts.hourly.demand_ls[i] ?? 0);
    const maxD = Math.max(10, ...demVals);
    const demPath = demVals
      .map((v, k) => {
        const x = (k / Math.max(1, demVals.length - 1)) * 600;
        const y = 140 - (v / maxD) * 125;
        return `${k === 0 ? 'M' : 'L'} ${x.toFixed(1)},${y.toFixed(1)}`;
      })
      .join(' ');

    const tankSeries = (['PLANT', 'T-RN', 'T-RH', 'T-Z1'] as const).map((tid, ti) => {
      const cap = mc.tanks[tid]?.cap ?? 3000;
      const col = ['#A855F7', '#0EA5E9', '#EF4444', '#10B981'][ti];
      const vals = idxs.map((i) => (ts.hourly.tanks[tid]?.[i] ?? 0) / Math.max(1, cap));
      const path = vals
        .map((v, k) => {
          const x = (k / Math.max(1, vals.length - 1)) * 600;
          const y = 140 - Math.max(0, Math.min(1, v)) * 125;
          return `${k === 0 ? 'M' : 'L'} ${x.toFixed(1)},${y.toFixed(1)}`;
        })
        .join(' ');
      return { tid, col, path };
    });

    const breakEvents = ts.events.filter((e) => e.kind === 'break' || e.kind === 'plant_out').slice(0, 40);
    return { demPath, maxD, tankSeries, breakEvents, len };
  }, [ts, tsWindowH, mc.tanks]);

  // Histogram bins for baseline 30-year shortage hours
  const histBins = useMemo(() => {
    const raw = baseExp?.raw_shortage_hours ?? [];
    if (raw.length === 0) return [];
    const maxV = Math.max(10, ...raw);
    const nBins = 8;
    const w = maxV / nBins;
    const bins = Array.from({ length: nBins }, (_, i) => ({
      lo: Math.round(i * w),
      hi: Math.round((i + 1) * w),
      count: 0,
    }));
    for (const v of raw) {
      const idx = Math.min(nBins - 1, Math.floor(v / Math.max(1e-6, w)));
      bins[idx].count += 1;
    }
    return bins;
  }, [baseExp]);

  const handleRunLive = async (e: React.FormEvent) => {
    e.preventDefault();
    setRunBusy(true);
    setRunErr(null);
    setRunStatus('إرسال المعاملات إلى SimPy...');
    try {
      const res = await runCustomSimulationJob(runForm, setRunStatus);
      setCustomRun(res);
      setRunStatus(`اكتمل التشغيل ${res.run_id} خلال ${res.elapsed_s}s`);
    } catch (err) {
      setRunErr(err instanceof Error ? err.message : String(err));
    } finally {
      setRunBusy(false);
    }
  };

  const handleExportAreasCsv = () => {
    downloadCsvFile(
      'new_assiut_63_areas_reliability.csv',
      ['Area ID', 'Arabic Name', 'Hayy', 'Feeder', 'Zone', 'Pop', 'Shortage h/yr', 'Unserved m3/yr', 'Pressure <1.5 bar (h/yr)', 'Min Op Pressure (bar)', 'Service Continuity (%)'],
      areaRows.map((a) => [
        a.id, a.name_ar, a.hayy, a.feeder, a.zone, a.pop,
        a.short_hours_mean, a.short_m3_mean, a.pressure_hours_mean,
        a.min_operating_pressure, a.service_continuity_pct,
      ]),
    );
  };

  const handleExportExperimentsCsv = () => {
    if (!expsData) return;
    downloadCsvFile(
      'new_assiut_experiments_A_to_J.csv',
      ['ID', 'Group', 'Label', 'Replications', 'Shortage Mean (h/yr)', '95% CI Low', '95% CI High', 'Unserved Mean (m3/yr)', 'Volumetric Reliability (%)', 'Breaks/yr', 'MTBF (h)', 'MTTR (h)', 'T-RH Valve Cycles/yr', 'Pump Energy (MWh/yr)'],
      expsData.experiments.map((e) => [
        e.id, e.group, e.label, e.shortage_hours.n,
        e.shortage_hours.mean, e.shortage_hours.ci95_low, e.shortage_hours.ci95_high,
        e.shortage_m3.mean, e.volumetric_reliability_pct.mean,
        e.breaks.mean, e.mtbf_h, e.mttr_h,
        e.rh_valve_cycles.mean, e.pump_energy_mwh.mean,
      ]),
    );
  };

  const expA = expsData?.experiments.find((e) => e.id === cmpA) ?? null;
  const expB = expsData?.experiments.find((e) => e.id === cmpB) ?? null;

  return (
    <div className="fixed inset-0 top-[3.25rem] z-30 flex flex-col bg-[#0B0E14] text-[#E6EDF3] md:flex-row">
      {/* Sidebar Navigation */}
      <aside className="flex shrink-0 flex-row gap-1 overflow-x-auto border-b border-white/[0.08] bg-[#0C111B] p-2.5 md:w-56 md:flex-col md:overflow-y-auto md:border-b-0 md:border-l">
        <div className="hidden items-center gap-2 px-2.5 py-2 text-[0.74rem] font-bold text-[#94A3B8] md:flex">
          <IconActivity size={14} className="text-[#38BDF8]" />
          <span>لوحة التحليلات الهندسية</span>
        </div>
        {NAV_ITEMS.map(({ id, label, Icon }) => {
          const active = section === id;
          return (
            <button
              key={id}
              type="button"
              onClick={() => setSection(id)}
              className={`inline-flex cursor-pointer items-center gap-2 whitespace-nowrap rounded-lg px-2.5 py-2 text-right text-xs transition ${
                active
                  ? 'border border-[#0EA5E9]/45 bg-[#0EA5E9]/14 font-semibold text-[#38BDF8] shadow-[inset_0_1px_0_rgba(56,189,248,0.12)]'
                  : 'border border-transparent text-[#94A3B8] hover:bg-white/[0.04] hover:text-[#F1F5F9]'
              }`}
            >
              <Icon size={14} className={active ? 'text-[#38BDF8]' : 'text-[#64748B]'} />
              <span>{label}</span>
            </button>
          );
        })}

        <div className="mt-auto hidden space-y-1.5 border-t border-white/[0.08] pt-3 md:block">
          <button
            type="button"
            onClick={handleExportAreasCsv}
            className="inline-flex w-full cursor-pointer items-center justify-center gap-1.5 rounded-lg border border-white/[0.09] bg-[#131926] px-2.5 py-2 text-[0.74rem] font-medium text-[#CBD5E1] transition hover:border-[#0EA5E9]/50 hover:bg-[#172030] hover:text-white"
          >
            <IconDownload size={13} className="text-[#38BDF8]" />
            <span>تصدير CSV للـ 61 منطقة</span>
          </button>
          <button
            type="button"
            onClick={handleExportExperimentsCsv}
            disabled={!expsData}
            className="inline-flex w-full cursor-pointer items-center justify-center gap-1.5 rounded-lg border border-white/[0.09] bg-[#131926] px-2.5 py-2 text-[0.74rem] font-medium text-[#CBD5E1] transition hover:border-[#0EA5E9]/50 hover:bg-[#172030] hover:text-white disabled:opacity-40"
          >
            <IconDownload size={13} className="text-[#38BDF8]" />
            <span>تصدير CSV للتجارب A–J</span>
          </button>
        </div>
      </aside>

      {/* Main Scrollable Content */}
      <main className="panel-scroll flex-1 overflow-y-auto p-4 md:p-6">
        {/* Top Context Banner */}
        <div className="mb-5 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-white/[0.08] bg-[#111724]/90 px-4 py-2.5 shadow-sm">
          <div className="flex flex-wrap items-center gap-2.5 text-xs">
            <span className="inline-flex items-center gap-1.5 font-bold text-[#F1F5F9]">
              <IconDroplet size={14} className="text-[#38BDF8]" />
              New Assiut Water — Engineering Analytics
            </span>
            <span dir="ltr" className="font-mono-num rounded-md border border-[#38BDF8]/25 bg-[#0EA5E9]/10 px-2 py-0.5 text-[0.72rem] text-[#38BDF8]">
              {customRun ? `Live Run: ${customRun.run_id}` : `Baseline MC (n=${mc.n_reps})`}
            </span>
            {valData && (
              <span
                className={`inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-[0.72rem] font-semibold ${
                  valData.failed > 0
                    ? 'border border-amber-500/30 bg-amber-950/60 text-amber-300'
                    : 'border border-emerald-500/30 bg-emerald-950/60 text-emerald-300'
                }`}
              >
                <IconShieldCheck size={12} />
                Validation: {valData.passed}/{valData.total_checks} PASS
                {valData.failed > 0 ? ` · ${valData.failed} FAIL` : ''}
              </span>
            )}
          </div>
          {customRun && (
            <button
              type="button"
              onClick={() => setCustomRun(null)}
              className="cursor-pointer rounded-lg border border-rose-500/40 bg-rose-950/50 px-2.5 py-1 text-[0.74rem] text-rose-200 transition hover:bg-rose-900/60"
            >
              العودة للمرجع الأساسي
            </button>
          )}
        </div>

        {/* SECTION 1B: 13 DECEMBER 500MM BREAK HISTORICAL REPLAY */}
        {section === 'break13dec' && <Break13DecPanel data={data} />}

        {/* SECTION 1: OVERVIEW KPIS */}
        {section === 'overview' && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
              {[
                {
                  title: 'إجمالي الطلب السنوي',
                  val: `${fmtInt(annualDemandM3)} m³`,
                  sub: '221.28 L/s متوسط · 85,344 نسمة',
                  src: 'design.areas[].q_avg',
                  accent: 'text-[#F1F5F9]',
                  Icon: IconDroplet,
                  iconColor: 'text-[#38BDF8] bg-[#0EA5E9]/12',
                },
                {
                  title: 'الإمداد الفعلي السنوي',
                  val: `${fmtInt(suppliedM3)} m³`,
                  sub: `موثوقية حجمية ${volReliabilityPct.toFixed(3)}%`,
                  src: 'annualDemand - mc.shortage_m3.mean',
                  accent: 'text-emerald-400',
                  Icon: IconCheckCircle,
                  iconColor: 'text-emerald-400 bg-emerald-500/12',
                },
                {
                  title: 'العجز الحجمي السنوي',
                  val: `${fmtInt(unmetM3)} m³`,
                  sub: baseExp ? `95% CI: ${fmtInt(baseExp.shortage_m3.ci95_low)}–${fmtInt(baseExp.shortage_m3.ci95_high)}` : `SD ±${fmtInt(mc.shortage_m3.sd)}`,
                  src: 'monte_carlo.shortage_m3.mean',
                  accent: 'text-amber-300',
                  Icon: IconAlertTriangle,
                  iconColor: 'text-amber-300 bg-amber-500/12',
                },
                {
                  title: 'ساعات العجز السنوية',
                  val: `${fmtNum(mc.shortage_hours.mean, 2)} h/yr`,
                  sub: baseExp ? `95% CI: ${baseExp.shortage_hours.ci95_low.toFixed(1)}–${baseExp.shortage_hours.ci95_high.toFixed(1)} h` : `وسيط ${mc.shortage_hours.median} h`,
                  src: 'monte_carlo.shortage_hours.mean',
                  accent: 'text-rose-400',
                  Icon: IconClock,
                  iconColor: 'text-rose-400 bg-rose-500/12',
                },
                {
                  title: 'كسور المواسير السنوية',
                  val: `${fmtNum(mc.breaks.mean, 2)} /yr`,
                  sub: `إصلاح ${fmtNum(mc.break_hours.mean, 1)} h/yr`,
                  src: 'monte_carlo.breaks.mean',
                  accent: 'text-amber-400',
                  Icon: IconWrench,
                  iconColor: 'text-amber-400 bg-amber-500/12',
                },
                {
                  title: 'إتاحة الطلمبات (N+1)',
                  val: fmtPct(pumpAvailAvg, 3),
                  sub: '5 مجموعات طلمبات (P-01..P-05)',
                  src: 'monte_carlo.availability_sim[P-01..P-05]',
                  accent: 'text-[#38BDF8]',
                  Icon: IconZap,
                  iconColor: 'text-[#38BDF8] bg-[#0EA5E9]/12',
                },
                {
                  title: 'أدنى ضغط تشغيلي',
                  val: worstOpPressure !== null ? `${fmtNum(worstOpPressure, 2)} bar` : 'غير متاح',
                  sub:
                    worstOpPressure !== null && worstOpPressure < 1.5
                      ? 'أقل من الحد التصميمي (1.50 bar)'
                      : 'متوافق مع الحد التصميمي (≥ 1.50 bar)',
                  src: 'experiments.area_reliability_ranking[].min_operating_pressure',
                  accent: worstOpPressure !== null && worstOpPressure < 1.5 ? 'text-rose-400' : 'text-cyan-300',
                  Icon: IconGauge,
                  iconColor:
                    worstOpPressure !== null && worstOpPressure < 1.5
                      ? 'text-rose-400 bg-rose-500/12'
                      : 'text-cyan-300 bg-cyan-500/12',
                },
                {
                  title: 'المناطق المتأثرة سنوياً',
                  val: areaRows.length > 0 ? `${areaRows.filter((a) => a.short_hours_mean > 0.1).length} / ${areaRows.length}` : 'غير متاح',
                  sub: areaRows.length > 0 ? '61 منطقة حقيقية (تخصيص حسب المنسوب)' : 'تعذر تحميل experiments.json',
                  src: 'experiments.area_reliability_ranking',
                  accent: 'text-[#F1F5F9]',
                  Icon: IconMapPin,
                  iconColor: 'text-[#94A3B8] bg-slate-500/15',
                },
                {
                  title: 'التخزين النشط يومياً',
                  val: `${fmtInt(storageActive)} m³`,
                  sub: `5 خزانات نشطة من ${fmtInt(storageInstalled)} m³ مركب`,
                  src: 'design.tanks (5 active / 2 isolated)',
                  accent: 'text-[#38BDF8]',
                  Icon: IconDatabase,
                  iconColor: 'text-[#38BDF8] bg-[#0EA5E9]/12',
                },
                {
                  title: 'استمرارية الخدمة الزمنية',
                  val: `${(100 * (1 - mc.shortage_hours.mean / Math.max(1, mc.hours_per_rep))).toFixed(3)}%`,
                  sub: `من ${fmtInt(mc.hours_per_rep)} ساعة محسوبة`,
                  src: '1 - shortage_hours / hours_per_rep',
                  accent: 'text-emerald-300',
                  Icon: IconShieldCheck,
                  iconColor: 'text-emerald-300 bg-emerald-500/12',
                },
              ].map((k) => {
                const KIcon = k.Icon;
                return (
                  <div
                    key={k.title}
                    data-src={k.src}
                    className="rounded-xl border border-white/[0.08] bg-[#111724]/90 p-3.5 shadow-sm transition hover:border-[#0EA5E9]/35 hover:bg-[#141C2B]"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="text-[0.74rem] font-medium text-[#94A3B8]">{k.title}</div>
                      <div className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg ${k.iconColor}`}>
                        <KIcon size={14} />
                      </div>
                    </div>
                    <div dir="ltr" className={`font-mono-num mt-2 text-right text-lg font-bold ${k.accent}`}>
                      {k.val}
                    </div>
                    <div className="mt-1 text-[0.7rem] text-[#64748B]">{k.sub}</div>
                  </div>
                );
              })}
            </div>

            {/* Quick Executive Insights Panel */}
            <div className="grid grid-cols-1 gap-3.5 lg:grid-cols-2">
              <div className="rounded-xl border border-white/[0.08] bg-[#111724]/90 p-4">
                <h3 className="mb-2.5 flex items-center gap-2 text-sm font-bold text-[#F1F5F9]">
                  <IconActivity size={15} className="text-[#38BDF8]" />
                  <span>ملخص النتائج الهندسية (بيانات فعلية)</span>
                </h3>
                <ul className="space-y-2 text-xs leading-relaxed text-[#CBD5E1]">
                  <li>• <strong>منحدر النمو السكاني</strong>: يبدأ بين 110,000 و135,000 نسمة (محطة 405 L/s مقابل ذروة 517.7 L/s عند 85,344 نسمة).</li>
                  <li>• <strong>تأثير التحكم الذكي (`hysteresis` / `demand_aware`)</strong>: يخفض تردد صمام خزان الرحاب بنسبة <strong>40.5%</strong> (`1,822 → 1,084` دورة/سنة) ويفعّل خزان `T-Z1` يومياً.</li>
                  <li>• <strong>تأثير طبقة الوكلاء (خزانات أسطح + 4 عربيات مياه)</strong>: يخفض الحجم غير المخدوم بنسبة <strong>50.4%</strong> (من `2,001` إلى `992 m³/yr` على 30 بذرة زوجية).</li>
                  <li>• <strong>هيدروليكا EPANET 2.2 PDD</strong>: نموذج كامل للـ 61 منطقة ومقترن بكسور SimPy (مع رصد شفاف لضغط `AREA-14` البالغ `1.44 bar` مقابل حد `1.50 bar`).</li>
                </ul>
              </div>
              <div className="rounded-xl border border-white/[0.08] bg-[#111724]/90 p-4">
                <h3 className="mb-2.5 flex items-center gap-2 text-sm font-bold text-[#F1F5F9]">
                  <IconAlertTriangle size={15} className="text-amber-400" />
                  <span>أعلى 5 مناطق تأثراً بالعجز (من 61 منطقة)</span>
                </h3>
                <div className="space-y-1.5 text-xs">
                  {areaRows.slice(0, 5).map((a) => (
                    <div key={a.id} className="flex items-center justify-between rounded border border-[#1E2532] bg-[#0E1117] px-2.5 py-1.5">
                      <div>
                        <span className="font-semibold text-[#E6EDF3]">{a.name_ar}</span>
                        <span className="mr-2 text-[0.7rem] text-[#8B949E]">{a.hayy} · {a.feeder}</span>
                      </div>
                      <span dir="ltr" className="font-mono-num font-semibold text-amber-300">
                        {a.short_hours_mean.toFixed(1)} h/yr · {fmtInt(a.short_m3_mean)} m³
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* SECTION 2: TIME-SERIES & DISTRIBUTION CHARTS */}
        {section === 'charts' && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-sm font-bold text-[#E6EDF3]">منحنيات التشغيل الزمنية وتوزيعات مونت كارلو</h2>
              <div className="flex items-center gap-1 text-xs">
                {[
                  { h: 48, lbl: '48 ساعة' },
                  { h: 168, lbl: 'أسبوع (168h)' },
                  { h: 720, lbl: 'شهر (720h)' },
                ].map((opt) => (
                  <button
                    key={opt.h}
                    type="button"
                    onClick={() => setTsWindowH(opt.h)}
                    className={`cursor-pointer rounded border px-2.5 py-1 ${
                      tsWindowH === opt.h
                        ? 'border-[#0EA5E9] bg-[#0EA5E9]/20 font-semibold text-[#38BDF8]'
                        : 'border-[#262D3B] bg-[#151A23] text-[#8B949E]'
                    }`}
                  >
                    {opt.lbl}
                  </button>
                ))}
              </div>
            </div>

            {tsChart && (
              <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
                <div data-src="timeseries.hourly.demand_ls" className="rounded-md border border-[#262D3B] bg-[#121721] p-3.5">
                  <div className="mb-2 flex items-center justify-between text-xs">
                    <span className="font-semibold text-[#E6EDF3]">الطلب الساعي للشبكة (L/s) — أول {tsChart.len} ساعة</span>
                    <span dir="ltr" className="font-mono-num text-[#38BDF8]">Max: {tsChart.maxD.toFixed(1)} L/s | Plant: 405 L/s</span>
                  </div>
                  <svg viewBox="0 0 600 155" className="h-44 w-full">
                    <line x1="0" y1="140" x2="600" y2="140" stroke="#262D3B" />
                    <line
                      x1="0"
                      y1={140 - (405 / tsChart.maxD) * 125}
                      x2="600"
                      y2={140 - (405 / tsChart.maxD) * 125}
                      stroke="#F43F5E"
                      strokeDasharray="4,4"
                    />
                    <path d={tsChart.demPath} fill="none" stroke="#38BDF8" strokeWidth="1.8" />
                  </svg>
                  <div className="mt-1 flex justify-between text-[0.7rem] text-[#8B949E]">
                    <span>0h</span>
                    <span className="text-rose-400">خط متقطع = طاقة المحطة 405 L/s</span>
                    <span>{tsChart.len}h</span>
                  </div>
                </div>

                <div data-src="timeseries.hourly.tanks" className="rounded-md border border-[#262D3B] bg-[#121721] p-3.5">
                  <div className="mb-2 flex flex-wrap items-center justify-between gap-2 text-xs">
                    <span className="font-semibold text-[#E6EDF3]">مناسيب الخزانات النشطة (% من السعة)</span>
                    <div className="flex items-center gap-2 text-[0.7rem]">
                      <span className="text-purple-400">■ PLANT</span>
                      <span className="text-sky-400">■ T-RN</span>
                      <span className="text-rose-400">■ T-RH</span>
                      <span className="text-emerald-400">■ T-Z1</span>
                    </div>
                  </div>
                  <svg viewBox="0 0 600 155" className="h-44 w-full">
                    <line x1="0" y1="140" x2="600" y2="140" stroke="#262D3B" />
                    <line x1="0" y1="15" x2="600" y2="15" stroke="#1E2532" strokeDasharray="3,3" />
                    {tsChart.tankSeries.map((s) => (
                      <path key={s.tid} d={s.path} fill="none" stroke={s.col} strokeWidth="1.5" />
                    ))}
                  </svg>
                  <div className="mt-1 flex justify-between text-[0.7rem] text-[#8B949E]">
                    <span>0h</span>
                    <span>0% – 100%</span>
                    <span>{tsChart.len}h</span>
                  </div>
                </div>
              </div>
            )}

            {/* Monte Carlo 30-Year Shortage Histogram */}
            {histBins.length > 0 && (
              <div data-src="experiments.json -> exp_A_baseline.raw_shortage_hours" className="rounded-md border border-[#262D3B] bg-[#121721] p-4">
                <div className="mb-2 flex items-center justify-between text-xs">
                  <span className="font-semibold text-[#E6EDF3]">توزيع ساعات العجز السنوية (30 سنة محاكاة مونت كارلو)</span>
                  <span dir="ltr" className="font-mono-num text-[#8B949E]">
                    P5={baseExp?.shortage_hours.p5}h · Median={baseExp?.shortage_hours.median}h · P95={baseExp?.shortage_hours.p95}h
                  </span>
                </div>
                <div className="flex h-36 items-end gap-2 pt-2">
                  {histBins.map((b, idx) => {
                    const maxC = Math.max(1, ...histBins.map((x) => x.count));
                    const pct = (b.count / maxC) * 100;
                    return (
                      <div key={idx} className="flex flex-1 flex-col items-center gap-1">
                        <span className="font-mono-num text-[0.7rem] text-[#38BDF8]">{b.count}</span>
                        <div className="w-full rounded-t bg-[#0EA5E9]/80" style={{ height: `${Math.max(4, pct)}%` }} />
                        <span dir="ltr" className="font-mono-num text-[0.65rem] text-[#8B949E]">
                          {b.lo}–{b.hi}h
                        </span>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        )}

        {/* SECTION 3: 63 SERVICE AREAS ANALYTICS */}
        {section === 'areas' && (
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
            <div className="space-y-2 lg:col-span-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <input
                  type="search"
                  value={areaQuery}
                  onChange={(e) => setAreaQuery(e.target.value)}
                  placeholder="ابحث بالاسم أو الحي أو المغذي (61 منطقة)..."
                  className="h-8 flex-1 rounded border border-[#262D3B] bg-[#121721] px-3 text-xs text-[#E6EDF3] placeholder-[#6B7686] focus:border-[#0EA5E9] focus:outline-none"
                />
                <select
                  value={areaSort}
                  onChange={(e) => setAreaSort(e.target.value as typeof areaSort)}
                  className="h-8 rounded border border-[#262D3B] bg-[#121721] px-2 text-xs text-[#E6EDF3]"
                >
                  <option value="short_hours">ترتيب حسب ساعات العجز</option>
                  <option value="short_m3">ترتيب حسب الحجم غير المخدوم</option>
                  <option value="pop">ترتيب حسب السكان</option>
                  <option value="pressure">ترتيب حسب أقل ضغط</option>
                </select>
              </div>
              <div className="max-h-[65vh] overflow-y-auto rounded-md border border-[#262D3B] bg-[#121721]">
                <table className="w-full border-collapse text-xs">
                  <thead className="sticky top-0 bg-[#0E1117] text-[#8B949E]">
                    <tr className="border-b border-[#262D3B] text-right">
                      <th className="p-2">المنطقة</th>
                      <th className="p-2">الحي</th>
                      <th className="p-2">المغذي</th>
                      <th className="p-2">السكان</th>
                      <th className="p-2">العجز (h/yr)</th>
                      <th className="p-2">م³ غير مخدوم</th>
                      <th className="p-2">الاستمرارية</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#1E232D]">
                    {!loadingExt && areaRows.length === 0 && (
                      <tr>
                        <td colSpan={7} className="p-4 text-center text-rose-300">
                          تعذر تحميل بيانات الـ 61 منطقة من <span dir="ltr" className="font-mono-num">experiments.json</span>{expsErr ? ` (${expsErr})` : ''}. لا يتم توليد قيم بديلة.
                        </td>
                      </tr>
                    )}
                    {filteredAreas.map((a) => (
                      <tr
                        key={a.id}
                        onClick={() => setSelectedAreaId(a.id)}
                        className={`cursor-pointer transition hover:bg-[#1B2230] ${
                          selectedArea?.id === a.id ? 'bg-[#0EA5E9]/15' : ''
                        }`}
                      >
                        <td className="p-2 font-semibold text-[#E6EDF3]">{a.name_ar}</td>
                        <td className="p-2 text-[#8B949E]">{a.hayy}</td>
                        <td dir="ltr" className="font-mono-num p-2 text-[#38BDF8]">{a.feeder} (Z{a.zone})</td>
                        <td dir="ltr" className="font-mono-num p-2">{fmtInt(a.pop)}</td>
                        <td dir="ltr" className="font-mono-num p-2 text-amber-300">{a.short_hours_mean.toFixed(1)}</td>
                        <td dir="ltr" className="font-mono-num p-2">{fmtInt(a.short_m3_mean)}</td>
                        <td dir="ltr" className="font-mono-num p-2 text-emerald-400">{a.service_continuity_pct.toFixed(2)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {selectedArea && (
              <div className="space-y-3 rounded-md border border-[#262D3B] bg-[#121721] p-4">
                <div className="text-[0.72rem] font-semibold text-[#8B949E]">تفاصيل المنطقة المختارة ({selectedArea.id})</div>
                <h3 className="text-base font-bold text-[#E6EDF3]">{selectedArea.name_ar}</h3>
                <div className="grid grid-cols-2 gap-2 rounded border border-[#1E2532] bg-[#0E1117] p-2.5 text-xs">
                  <span>الحي: <strong>{selectedArea.hayy}</strong></span>
                  <span>المغذي: <strong dir="ltr" className="font-mono-num text-[#38BDF8]">{selectedArea.feeder}</strong></span>
                  <span>النطاق: <strong dir="ltr" className="font-mono-num">Zone {selectedArea.zone}</strong></span>
                  <span>السكان: <strong dir="ltr" className="font-mono-num">{fmtInt(selectedArea.pop)}</strong></span>
                  <span>ساعات العجز: <strong dir="ltr" className="font-mono-num text-amber-300">{selectedArea.short_hours_mean.toFixed(2)} h/yr</strong></span>
                  <span>العجز الحجمي: <strong dir="ltr" className="font-mono-num">{fmtInt(selectedArea.short_m3_mean)} m³</strong></span>
                  <span>ضغط &lt; 1.5 bar: <strong dir="ltr" className="font-mono-num">{selectedArea.pressure_hours_mean.toFixed(1)} h/yr</strong></span>
                  <span>أدنى ضغط تشغيلي: <strong dir="ltr" className="font-mono-num">{selectedArea.min_operating_pressure.toFixed(2)} bar</strong></span>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const geo = data.areas.find((x) => x.id === selectedArea.id);
                    if (geo) {
                      selectAsset(geo.id, 'area');
                      setFocusAreaId(geo.id);
                      setActiveTab('overview');
                      flyToLatLon(geo.lat, geo.lon, 15.5);
                    }
                  }}
                  className="w-full cursor-pointer rounded bg-[#0284C7] py-2 text-xs font-semibold text-white hover:bg-[#0369A1]"
                >
                  الانتقال للمنطقة على الخريطة ثلاثية الأبعاد
                </button>
              </div>
            )}
          </div>
        )}

        {/* SECTION 4: TANKS, PUMPS & SMART CONTROL */}
        {section === 'control' && (
          <div className="space-y-4">
            <h2 className="text-sm font-bold text-[#E6EDF3]">مقارنة سياسات التحكم الذكي (30 سنة مونت كارلو مقترنة)</h2>
            {ctrlData ? (
              <div className="overflow-x-auto rounded-md border border-[#262D3B] bg-[#121721]">
                <table className="w-full border-collapse text-xs">
                  <thead className="bg-[#0E1117] text-[#8B949E]">
                    <tr className="border-b border-[#262D3B] text-right">
                      <th className="p-2.5">السياسة</th>
                      <th className="p-2.5">العجز (h/yr)</th>
                      <th className="p-2.5">م³ غير مخدوم</th>
                      <th className="p-2.5">تجاوز الضغط (h)</th>
                      <th className="p-2.5">دورات T-RH/سنة</th>
                      <th className="p-2.5">دورات T-Z1/سنة</th>
                      <th className="p-2.5">تشغيل P-05/سنة</th>
                      <th className="p-2.5">دورات PRV</th>
                      <th className="p-2.5">طاقة الضخ (MWh/yr)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#1E232D]">
                    {ctrlData.policies.map((p) => (
                      <tr key={p.policy} className={p.policy === 'demand_aware' ? 'bg-emerald-950/25' : ''}>
                        <td dir="ltr" className="font-mono-num p-2.5 font-bold text-[#38BDF8]">{p.policy}</td>
                        <td dir="ltr" className="font-mono-num p-2.5">{p.shortage_hours_mean.toFixed(2)} ± {p.shortage_hours_sd.toFixed(1)}</td>
                        <td dir="ltr" className="font-mono-num p-2.5">{fmtInt(p.shortage_m3_mean)}</td>
                        <td dir="ltr" className="font-mono-num p-2.5">{p.pressure_violation_h_mean.toFixed(1)}</td>
                        <td dir="ltr" className="font-mono-num p-2.5 font-semibold text-amber-300">{p.rh_valve_cycles_yr.toFixed(1)}</td>
                        <td dir="ltr" className="font-mono-num p-2.5">{p.z1_valve_cycles_yr.toFixed(1)}</td>
                        <td dir="ltr" className="font-mono-num p-2.5">{p.p05_starts_yr.toFixed(1)}</td>
                        <td dir="ltr" className="font-mono-num p-2.5 text-emerald-400">{p.prv_discrete_cycles_yr.toFixed(1)}</td>
                        <td dir="ltr" className="font-mono-num p-2.5">{fmtNum(p.pump_energy_mwh_yr, 1)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="text-xs text-[#8B949E]">{loadingExt ? 'جارٍ تحميل بيانات التحكم...' : 'شغّل simulation/control_policies.py لتوليد البيانات.'}</div>
            )}
          </div>
        )}

        {/* SECTION 5: DISPATCH POLICIES & TANKER FLEET */}
        {section === 'dispatch' && (
          <div className="space-y-4">
            <h2 className="text-sm font-bold text-[#E6EDF3]">سياسات توجيه فرق الصيانة وحجم أسطول عربيات المياه</h2>
            {dispData ? (
              <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
                <div className="overflow-x-auto rounded-md border border-[#262D3B] bg-[#121721] p-3">
                  <div className="mb-2 text-xs font-bold text-[#E6EDF3]">مقارنة سياسات التوجيه (إجهاد 3× كسور · فريق واحد)</div>
                  <table className="w-full border-collapse text-xs">
                    <thead className="border-b border-[#262D3B] text-right text-[#8B949E]">
                      <tr>
                        <th className="py-1.5">السياسة</th>
                        <th className="py-1.5">العجز (h/yr)</th>
                        <th className="py-1.5">انتظار (h)</th>
                        <th className="py-1.5">استجابة (h)</th>
                        <th className="py-1.5">أقصى صف</th>
                        <th className="py-1.5">إشغال %</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#1E232D]">
                      {dispData.dispatch_stress_3x_1crew.map((r) => (
                        <tr key={r.policy}>
                          <td dir="ltr" className="font-mono-num py-1.5 font-semibold text-[#38BDF8]">{r.policy}</td>
                          <td dir="ltr" className="font-mono-num py-1.5">{r.shortage_hours_mean.toFixed(2)}</td>
                          <td dir="ltr" className="font-mono-num py-1.5">{r.avg_wait_h.toFixed(3)}</td>
                          <td dir="ltr" className="font-mono-num py-1.5">{r.avg_response_h.toFixed(3)}</td>
                          <td dir="ltr" className="font-mono-num py-1.5">{r.max_queue_len}</td>
                          <td dir="ltr" className="font-mono-num py-1.5">{r.crew_utilization_pct.toFixed(2)}%</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="overflow-x-auto rounded-md border border-[#262D3B] bg-[#121721] p-3">
                  <div className="mb-2 text-xs font-bold text-[#E6EDF3]">تأثير عدد عربيات المياه (20 م³ لكل عربية)</div>
                  <table className="w-full border-collapse text-xs">
                    <thead className="border-b border-[#262D3B] text-right text-[#8B949E]">
                      <tr>
                        <th className="py-1.5">العربيات</th>
                        <th className="py-1.5">العجز (h/yr)</th>
                        <th className="py-1.5">م³ غير مخدوم</th>
                        <th className="py-1.5">إمداد العربيات (m³)</th>
                        <th className="py-1.5">خزانات المنازل (m³)</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#1E232D]">
                      {dispData.tanker_fleet_comparison.map((r) => (
                        <tr key={r.n_tankers}>
                          <td dir="ltr" className="font-mono-num py-1.5 font-bold text-[#38BDF8]">{r.n_tankers}</td>
                          <td dir="ltr" className="font-mono-num py-1.5">{r.shortage_hours_mean.toFixed(2)}</td>
                          <td dir="ltr" className="font-mono-num py-1.5 font-semibold text-emerald-400">{fmtInt(r.shortage_m3_mean)}</td>
                          <td dir="ltr" className="font-mono-num py-1.5">{fmtInt(r.tanker_delivered_m3_mean)}</td>
                          <td dir="ltr" className="font-mono-num py-1.5">{fmtInt(r.hh_buffered_m3_mean)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ) : (
              <div className="text-xs text-[#8B949E]">{loadingExt ? 'جارٍ تحميل بيانات التوجيه...' : 'غير متاح.'}</div>
            )}
          </div>
        )}

        {/* SECTION 6: EXPERIMENTS A–J */}
        {section === 'experiments' && (
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-[#E6EDF3]">مصفوفة التجارب الهندسية A–J مع فترات الثقة 95% والموثوقية</h2>
              <button
                type="button"
                onClick={handleExportExperimentsCsv}
                disabled={!expsData}
                className="cursor-pointer rounded border border-[#0EA5E9]/50 bg-[#0EA5E9]/15 px-3 py-1 text-xs font-semibold text-[#38BDF8]"
              >
                تصدير CSV
              </button>
            </div>
            {expsData ? (
              <div className="overflow-x-auto rounded-md border border-[#262D3B] bg-[#121721]">
                <table className="w-full border-collapse text-xs">
                  <thead className="bg-[#0E1117] text-[#8B949E]">
                    <tr className="border-b border-[#262D3B] text-right">
                      <th className="p-2">التجربة</th>
                      <th className="p-2">n</th>
                      <th className="p-2">العجز (h/yr) [95% CI]</th>
                      <th className="p-2">م³ غير مخدوم</th>
                      <th className="p-2">الموثوقية %</th>
                      <th className="p-2">MTBF / MTTR</th>
                      <th className="p-2">دورات T-RH</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#1E232D]">
                    {expsData.experiments.map((e) => (
                      <tr key={e.id} className="hover:bg-[#1B2230]">
                        <td className="p-2">
                          <div className="font-semibold text-[#E6EDF3]">{e.label}</div>
                          <div className="text-[0.68rem] text-[#8B949E]">{e.group}</div>
                        </td>
                        <td dir="ltr" className="font-mono-num p-2">{e.shortage_hours.n}</td>
                        <td dir="ltr" className="font-mono-num p-2 font-semibold text-amber-300">
                          {e.shortage_hours.mean.toFixed(1)} [{e.shortage_hours.ci95_low.toFixed(1)}–{e.shortage_hours.ci95_high.toFixed(1)}]
                        </td>
                        <td dir="ltr" className="font-mono-num p-2">{fmtInt(e.shortage_m3.mean)}</td>
                        <td dir="ltr" className="font-mono-num p-2 text-emerald-400">{e.volumetric_reliability_pct.mean.toFixed(3)}%</td>
                        <td dir="ltr" className="font-mono-num p-2 text-[#8B949E]">{e.mtbf_h.toFixed(0)}h / {e.mttr_h.toFixed(1)}h</td>
                        <td dir="ltr" className="font-mono-num p-2">{e.rh_valve_cycles.mean.toFixed(0)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="text-xs text-[#8B949E]">{loadingExt ? 'جارٍ تحميل التجارب A–J...' : 'شغّل simulation/experiments.py أولاً.'}</div>
            )}
          </div>
        )}

        {/* SECTION 7: INTERACTIVE SCENARIO COMPARATOR */}
        {section === 'compare' && expsData && (
          <div className="space-y-4">
            <h2 className="text-sm font-bold text-[#E6EDF3]">مقارنة تفاعلية بين سيناريوهين (A مقابل B)</h2>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <label className="flex flex-col gap-1 text-xs">
                <span className="text-[#8B949E]">السيناريو المرجعي (A)</span>
                <select value={cmpA} onChange={(e) => setCmpA(e.target.value)} className="rounded border border-[#262D3B] bg-[#121721] p-2 text-[#E6EDF3]">
                  {expsData.experiments.map((e) => (
                    <option key={e.id} value={e.id}>{e.label}</option>
                  ))}
                </select>
              </label>
              <label className="flex flex-col gap-1 text-xs">
                <span className="text-[#8B949E]">السيناريو البديل (B)</span>
                <select value={cmpB} onChange={(e) => setCmpB(e.target.value)} className="rounded border border-[#262D3B] bg-[#121721] p-2 text-[#E6EDF3]">
                  {expsData.experiments.map((e) => (
                    <option key={e.id} value={e.id}>{e.label}</option>
                  ))}
                </select>
              </label>
            </div>
            {expA && expB && (
              <div className="overflow-x-auto rounded-md border border-[#262D3B] bg-[#121721]">
                <table className="w-full border-collapse text-xs">
                  <thead className="bg-[#0E1117] text-[#8B949E]">
                    <tr className="border-b border-[#262D3B] text-right">
                      <th className="p-2.5">المؤشر</th>
                      <th className="p-2.5">سيناريو A</th>
                      <th className="p-2.5">سيناريو B</th>
                      <th className="p-2.5">الفرق (B - A)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#1E232D]">
                    {[
                      { name: 'ساعات العجز (h/yr)', a: expA.shortage_hours.mean, b: expB.shortage_hours.mean, lowerBetter: true, d: 2 },
                      { name: 'الحجم غير المخدوم (m³/yr)', a: expA.shortage_m3.mean, b: expB.shortage_m3.mean, lowerBetter: true, d: 1 },
                      { name: 'الموثوقية الحجمية (%)', a: expA.volumetric_reliability_pct.mean, b: expB.volumetric_reliability_pct.mean, lowerBetter: false, d: 3 },
                      { name: 'دورات صمام الرحاب (/yr)', a: expA.rh_valve_cycles.mean, b: expB.rh_valve_cycles.mean, lowerBetter: true, d: 1 },
                      { name: 'ساعات انخفاض الضغط (h/yr)', a: expA.pressure_violation_h.mean, b: expB.pressure_violation_h.mean, lowerBetter: true, d: 1 },
                      { name: 'طاقة الضخ (MWh/yr)', a: expA.pump_energy_mwh.mean, b: expB.pump_energy_mwh.mean, lowerBetter: true, d: 1 },
                    ].map((row) => {
                      const diff = row.b - row.a;
                      const good = row.lowerBetter ? diff <= 0 : diff >= 0;
                      return (
                        <tr key={row.name}>
                          <td className="p-2.5 font-medium text-[#E6EDF3]">{row.name}</td>
                          <td dir="ltr" className="font-mono-num p-2.5">{row.a.toFixed(row.d)}</td>
                          <td dir="ltr" className="font-mono-num p-2.5">{row.b.toFixed(row.d)}</td>
                          <td dir="ltr" className={`font-mono-num p-2.5 font-bold ${good ? 'text-emerald-400' : 'text-rose-400'}`}>
                            {diff >= 0 ? '+' : ''}{diff.toFixed(row.d)}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* SECTION 8: LIVE INTERACTIVE SIMULATION RUNNER & RUN EXPLORER */}
        {section === 'runner' && (
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <form onSubmit={handleRunLive} className="space-y-3 rounded-md border border-[#262D3B] bg-[#121721] p-4">
              <h2 className="text-sm font-bold text-[#E6EDF3]">
                {PYTHON_BACKEND_AVAILABLE
                  ? 'تشغيل محاكاة حية عبر Python SimPy Backend'
                  : 'تشغيل محاكاة حية عبر محرك المتصفح (TypeScript Port)'}
              </h2>
              {!LIVE_SIM_AVAILABLE && (
                <div className="rounded border border-amber-500/40 bg-amber-950/30 px-3 py-2 text-xs leading-relaxed text-amber-200">
                  {STATIC_MODE_NOTE_AR}
                </div>
              )}
              <div className="grid grid-cols-2 gap-2.5 text-xs">
                <label className="flex flex-col gap-1">
                  <span className="text-[#8B949E]">السكان</span>
                  <input type="number" dir="ltr" value={runForm.population} onChange={(e) => setRunForm({ ...runForm, population: Number(e.target.value) })} className="font-mono-num rounded border border-[#262D3B] bg-[#0B0E14] px-2 py-1.5 text-[#E6EDF3]" />
                </label>
                <label className="flex flex-col gap-1">
                  <span className="text-[#8B949E]">مضاعف الكسور</span>
                  <input type="number" step="0.5" dir="ltr" value={runForm.break_scale} onChange={(e) => setRunForm({ ...runForm, break_scale: Number(e.target.value) })} className="font-mono-num rounded border border-[#262D3B] bg-[#0B0E14] px-2 py-1.5 text-[#E6EDF3]" />
                </label>
                <label className="flex flex-col gap-1">
                  <span className="text-[#8B949E]">عدد فرق الصيانة</span>
                  <input type="number" min={1} max={6} dir="ltr" value={runForm.n_repair_crews} onChange={(e) => setRunForm({ ...runForm, n_repair_crews: Number(e.target.value) })} className="font-mono-num rounded border border-[#262D3B] bg-[#0B0E14] px-2 py-1.5 text-[#E6EDF3]" />
                </label>
                <label className="flex flex-col gap-1">
                  <span className="text-[#8B949E]">سياسة توجيه الفرق</span>
                  <select value={runForm.dispatch_policy ?? 'fcfs'} onChange={(e) => setRunForm({ ...runForm, dispatch_policy: e.target.value as SimulationInputParams['dispatch_policy'] })} className="rounded border border-[#262D3B] bg-[#0B0E14] px-2 py-1.5 text-[#E6EDF3]">
                    <option value="fcfs">FCFS</option>
                    <option value="priority">Priority (Trunks First)</option>
                    <option value="nearest">Nearest Crew</option>
                    <option value="severity">Severity (Max Pop)</option>
                  </select>
                </label>
                <label className="flex flex-col gap-1">
                  <span className="text-[#8B949E]">سياسة التحكم الذكي</span>
                  <select value={runForm.control_policy ?? 'hysteresis'} onChange={(e) => setRunForm({ ...runForm, control_policy: e.target.value as SimulationInputParams['control_policy'] })} className="rounded border border-[#262D3B] bg-[#0B0E14] px-2 py-1.5 text-[#E6EDF3]">
                    <option value="legacy">Legacy</option>
                    <option value="hysteresis">Hysteresis (25% Band)</option>
                    <option value="demand_aware">Demand-Aware Night Pre-Fill</option>
                  </select>
                </label>
                <label className="flex flex-col gap-1">
                  <span className="text-[#8B949E]">عدد عربيات المياه</span>
                  <input type="number" min={0} max={10} dir="ltr" value={runForm.n_tankers ?? 4} onChange={(e) => setRunForm({ ...runForm, n_tankers: Number(e.target.value) })} className="font-mono-num rounded border border-[#262D3B] bg-[#0B0E14] px-2 py-1.5 text-[#E6EDF3]" />
                </label>
              </div>
              <div className="flex flex-wrap gap-4 text-xs">
                <label className="flex cursor-pointer items-center gap-1.5">
                  <input type="checkbox" checked={Boolean(runForm.enable_agents)} onChange={(e) => setRunForm({ ...runForm, enable_agents: e.target.checked })} className="accent-[#0EA5E9]" />
                  <span>تفعيل طبقة الوكلاء (خزانات أسطح + عربيات مياه)</span>
                </label>
                <label className="flex cursor-pointer items-center gap-1.5">
                  <input type="checkbox" checked={runForm.power_outage} onChange={(e) => setRunForm({ ...runForm, power_outage: e.target.checked })} className="accent-[#0EA5E9]" />
                  <span>انقطاع كهرباء بدون مولدات</span>
                </label>
              </div>
              {runStatus && <div className="rounded border border-[#0EA5E9]/40 bg-[#0EA5E9]/10 px-2.5 py-1.5 text-xs text-[#38BDF8]">{runStatus}</div>}
              {runErr && <div className="rounded border border-rose-500/40 bg-rose-950/50 px-2.5 py-1.5 text-xs text-rose-300">{runErr}</div>}
              <div className="flex gap-2">
                <button type="submit" disabled={runBusy || !LIVE_SIM_AVAILABLE} className="grad-purple-magenta flex-1 cursor-pointer rounded py-2 text-xs font-semibold disabled:cursor-not-allowed disabled:opacity-45">
                  {runBusy ? 'جارٍ التنفيذ الفعلي...' : LIVE_SIM_AVAILABLE ? 'تشغيل المحاكاة الحية' : 'التشغيل الحي يتطلب النسخة المحلية'}
                </button>
                <button
                  type="button"
                  onClick={() => setRunForm({ ...DEFAULT_SIM_PARAMS, population: data.results.design_p.pop })}
                  className="cursor-pointer rounded border border-[#262D3B] bg-[#151A23] px-3 py-2 text-xs text-[#C9D1D9]"
                >
                  استعادة الافتراضي
                </button>
              </div>
            </form>

            {/* Run History Explorer */}
            <div className="space-y-2 rounded-md border border-[#262D3B] bg-[#121721] p-4">
              <h2 className="text-sm font-bold text-[#E6EDF3]">سجل التشغيلات السابقة ({runHistory.length})</h2>
              {runHistory.length === 0 ? (
                <div className="text-xs text-[#8B949E]">لم يتم تشغيل سيناريو مخصص في هذه الجلسة بعد.</div>
              ) : (
                <div className="space-y-2">
                  {runHistory.map((r) => (
                    <div
                      key={r.run_id}
                      onClick={() => setCustomRun(r)}
                      className={`cursor-pointer rounded border p-2.5 text-xs transition ${
                        customRun?.run_id === r.run_id
                          ? 'border-[#0EA5E9] bg-[#0EA5E9]/15'
                          : 'border-[#262D3B] bg-[#0E1117] hover:border-[#3A4559]'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span dir="ltr" className="font-mono-num font-bold text-[#38BDF8]">{r.run_id}</span>
                        <span dir="ltr" className="font-mono-num text-[0.7rem] text-[#8B949E]">{r.elapsed_s}s · n={r.inputs.n_reps}</span>
                      </div>
                      <div dir="ltr" className="font-mono-num mt-1 text-[0.74rem] text-[#C9D1D9]">
                        Shortage: {r.monte_carlo.shortage_hours.mean.toFixed(1)} h/yr · {fmtInt(r.monte_carlo.shortage_m3.mean)} m³
                      </div>
                      <div className="mt-0.5 text-[0.68rem] text-[#8B949E]">
                        Pop {fmtInt(r.inputs.population)} · Break {r.inputs.break_scale}× · Crews {r.inputs.n_repair_crews}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* SECTION 9: VALIDATION & EXPORT */}
        {section === 'validation' && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-sm font-bold text-[#E6EDF3]">نتائج التحقق الهيدروليكي والفيزيائي (Phase 1 Validation)</h2>
              <div className="flex gap-2">
                <button type="button" onClick={handleExportAreasCsv} className="cursor-pointer rounded border border-[#0EA5E9]/50 bg-[#0EA5E9]/15 px-3 py-1 text-xs font-semibold text-[#38BDF8]">
                  CSV المناطق (61)
                </button>
                <button type="button" onClick={handleExportExperimentsCsv} disabled={!expsData} className="cursor-pointer rounded border border-[#0EA5E9]/50 bg-[#0EA5E9]/15 px-3 py-1 text-xs font-semibold text-[#38BDF8] disabled:opacity-40">
                  CSV التجارب (A–J)
                </button>
                <button type="button" onClick={() => window.print()} className="cursor-pointer rounded border border-[#262D3B] bg-[#151A23] px-3 py-1 text-xs font-medium text-[#E6EDF3]">
                  طباعة / PDF
                </button>
              </div>
            </div>
            {valData ? (
              <div className="overflow-x-auto rounded-md border border-[#262D3B] bg-[#121721]">
                <table className="w-full border-collapse text-xs">
                  <thead className="bg-[#0E1117] text-[#8B949E]">
                    <tr className="border-b border-[#262D3B] text-right">
                      <th className="p-2">الفئة</th>
                      <th className="p-2">الاختبار</th>
                      <th className="p-2">المتوقع</th>
                      <th className="p-2">النتيجة الفعلية</th>
                      <th className="p-2">الحالة</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#1E232D]">
                    {valData.checks.map((c) => (
                      <tr key={c.name}>
                        <td className="p-2 text-[#8B949E]">{c.category}</td>
                        <td className="p-2 font-semibold text-[#E6EDF3]">{c.name}</td>
                        <td dir="ltr" className="font-mono-num p-2 text-[#8B949E]">{c.expected}</td>
                        <td dir="ltr" className="font-mono-num p-2 text-[#C9D1D9]">{c.actual}</td>
                        <td className="p-2">
                          <span className={`rounded px-1.5 py-0.5 text-[0.7rem] font-bold ${c.status === 'PASS' ? 'bg-emerald-950/70 text-emerald-300' : 'bg-rose-950/70 text-rose-300'}`}>
                            {c.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="text-xs text-[#8B949E]">جارٍ تحميل تقرير التحقق...</div>
            )}
          </div>
        )}
      </main>
    </div>
  );
};
