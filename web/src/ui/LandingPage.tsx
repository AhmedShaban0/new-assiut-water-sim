import React from 'react';
import type { LoadedDataset } from '../data/types';
import { assetUrl } from '../lib/baseUrl';
import { fmtInt } from '../lib/format';

interface LandingPageProps {
  data: LoadedDataset | null;
  onEnterApp: (initialTab?: 'operations' | 'dashboard') => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ data, onEnterApp }) => {
  const pop = data ? data.results.design_p.pop : 85344;
  const areaCount = data ? data.areas.length : 61;
  const plantLs = data ? data.design.params.plant_ls : 405;
  const activeStorageM3 = 14000;

  return (
    <div
      dir="rtl"
      lang="ar"
      className="relative min-h-screen w-full overflow-x-hidden overflow-y-auto bg-[#080D16] text-[#E8EEF5] selection:bg-[#0EA5E9]/30 selection:text-white"
    >
      {/* Atmospheric New Assiut City Satellite Orthophoto Backdrop */}
      <div aria-hidden="true" className="pointer-events-none fixed inset-0 z-0 overflow-hidden">
        <img
          src={assetUrl('geo/basemap.webp')}
          alt=""
          className="h-full w-full scale-[1.03] object-cover object-center opacity-[0.22] saturate-[0.75]"
        />
        {/* Directional scrim: deep navy on reading side (right in RTL), slightly clearer over city map (left) */}
        <div
          className="absolute inset-0"
          style={{
            background:
              'linear-gradient(255deg, rgba(8,13,22,0.96) 0%, rgba(8,13,22,0.88) 46%, rgba(8,13,22,0.68) 100%)',
          }}
        />
        <div
          className="absolute inset-0"
          style={{
            background:
              'radial-gradient(ellipse 70% 55% at 22% 48%, rgba(14,165,233,0.11) 0%, transparent 72%)',
          }}
        />
        {/* Subtle hydraulic trunk schematic overlay */}
        <svg
          viewBox="0 0 1440 900"
          preserveAspectRatio="xMidYMid slice"
          className="absolute inset-0 h-full w-full opacity-[0.18]"
        >
          <path
            d="M -40 720 C 160 660, 260 520, 430 470 C 590 422, 740 440, 960 360 C 1150 290, 1290 210, 1480 180"
            fill="none"
            stroke="#38BDF8"
            strokeWidth="1.4"
            strokeDasharray="6 6"
          />
          <path
            d="M 430 470 C 510 380, 620 290, 790 230"
            fill="none"
            stroke="#0EA5E9"
            strokeWidth="1.1"
          />
          <path
            d="M 430 470 C 480 570, 580 650, 740 710"
            fill="none"
            stroke="#0EA5E9"
            strokeWidth="1.1"
          />
          <circle cx="430" cy="470" r="4.5" fill="#38BDF8" />
          <circle cx="790" cy="230" r="3.5" fill="#38BDF8" />
          <circle cx="960" cy="360" r="3.5" fill="#38BDF8" />
          <circle cx="740" cy="710" r="3.5" fill="#38BDF8" />
        </svg>
      </div>

      {/* Foreground Content */}
      <div className="relative z-10 mx-auto flex min-h-screen max-w-6xl flex-col justify-between px-6 py-7 sm:px-10 sm:py-9 lg:px-12">
        {/* Top Minimal Brand Header */}
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.08] pb-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#0EA5E9]/35 bg-[#0EA5E9]/12 text-[#38BDF8]">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9">
                <path d="M12 2.7C12 2.7 5.5 10.1 5.5 14.6a6.5 6.5 0 1 0 13 0C18.5 10.1 12 2.7 12 2.7z" />
              </svg>
            </div>
            <div>
              <div className="text-sm font-bold tracking-tight text-[#E8EEF5]">
                New Assiut Water Digital Twin
              </div>
              <div className="text-xs text-[#8E9DB2]">
                منصة التوأم الرقمي والمحاكاة الهيدروليكية — مدينة أسيوط الجديدة
              </div>
            </div>
          </div>

          <div
            dir="ltr"
            className="hidden items-center gap-2 rounded-full border border-white/[0.09] bg-[#101826]/75 px-3.5 py-1.5 text-xs text-[#8E9DB2] backdrop-blur-md sm:flex"
          >
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
            <span>27.2606°N, 31.2949°E · New Assiut City, Egypt</span>
          </div>
        </header>

        {/* Hero Main Section */}
        <main className="my-auto py-10 lg:py-12">
          <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12 lg:gap-12">
            {/* Right Column (RTL): Project Identity, Description & Entry CTAs */}
            <div className="space-y-6 lg:col-span-7">
              <div className="space-y-3">
                <p className="text-sm font-medium text-[#38BDF8]">
                  مشروع تخرج هندسي · الهندسة المدنية ونظم المياه الذكية
                </p>
                <h1 className="text-3xl leading-[1.28] font-bold tracking-tight text-[#E8EEF5] sm:text-4xl lg:text-[2.75rem]">
                  التوأم الرقمي لشبكة مياه الشرب بمدينة أسيوط الجديدة
                </h1>
                <p dir="ltr" className="text-right text-sm font-medium text-[#8E9DB2] sm:text-base">
                  Hydraulic-Stochastic Digital Twin &amp; Reliability Analytics Platform
                </p>
              </div>

              <p className="max-w-[60ch] text-base leading-relaxed text-[#B8C4D4]">
                نموذج هندسي تفاعلي ثلاثي الأبعاد يربط الشبكة الفعلية لمدينة أسيوط الجديدة — من المأخذ
                النيلي ومحطة التنقية (<span dir="ltr" className="font-mono-num text-[#E8EEF5]">{plantLs} L/s</span>) حتى الخزانات والمضخات والـ{' '}
                <span dir="ltr" className="font-mono-num text-[#E8EEF5]">{areaCount}</span> منطقة سكنية — بمحاكاة هيدروليكية حقيقية (WNTR / EPANET 2.2) ومحاكاة أعطال وصيانة عشوائية (SimPy) لاختبار الاعتمادية وسيناريوهات الكسور والنمو السكاني.
              </p>

              {/* Primary & Secondary Actions */}
              <div className="flex flex-wrap items-center gap-3.5 pt-2">
                <button
                  type="button"
                  onClick={() => onEnterApp('operations')}
                  className="inline-flex cursor-pointer items-center justify-center gap-2.5 rounded-xl bg-[#0EA5E9] px-7 py-3.5 text-sm font-bold text-[#06101B] shadow-[0_10px_30px_rgba(14,165,233,0.28)] transition hover:bg-[#38BDF8] focus:outline-none focus:ring-2 focus:ring-[#38BDF8] focus:ring-offset-2 focus:ring-offset-[#080D16] sm:text-base"
                >
                  <span>الدخول إلى التوأم الرقمي والخريطة</span>
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
                    <path d="M15 18l-6-6 6-6" />
                  </svg>
                </button>

                <button
                  type="button"
                  onClick={() => onEnterApp('dashboard')}
                  className="inline-flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-white/[0.14] bg-[#101826]/80 px-5 py-3.5 text-sm font-semibold text-[#E8EEF5] backdrop-blur-md transition hover:border-[#38BDF8]/60 hover:bg-[#152033] focus:outline-none focus:ring-2 focus:ring-[#38BDF8]/60 sm:text-base"
                >
                  <span>فتح لوحة التحليلات الهندسية</span>
                </button>
              </div>

              {/* Quiet Ground-Truth Engineering Strip */}
              <div className="grid grid-cols-2 gap-3 pt-4 sm:grid-cols-4">
                <div className="rounded-xl border border-white/[0.08] bg-[#101826]/70 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#E8EEF5]">
                    {fmtInt(pop)}
                  </div>
                  <div className="mt-0.5 text-xs text-[#8E9DB2]">نسمة مخدومة</div>
                </div>
                <div className="rounded-xl border border-white/[0.08] bg-[#101826]/70 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#E8EEF5]">
                    {areaCount}
                  </div>
                  <div className="mt-0.5 text-xs text-[#8E9DB2]">منطقة فعلية بالمدينة</div>
                </div>
                <div className="rounded-xl border border-white/[0.08] bg-[#101826]/70 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#E8EEF5]">
                    {plantLs} L/s
                  </div>
                  <div className="mt-0.5 text-xs text-[#8E9DB2]">طاقة محطة التنقية</div>
                </div>
                <div className="rounded-xl border border-white/[0.08] bg-[#101826]/70 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#E8EEF5]">
                    {fmtInt(activeStorageM3)} m³
                  </div>
                  <div className="mt-0.5 text-xs text-[#8E9DB2]">تخزين فعّال (5 خزانات)</div>
                </div>
              </div>
            </div>

            {/* Left Column (RTL): Academic Supervision Portrait Card */}
            <div className="lg:col-span-5">
              <aside className="mx-auto max-w-sm overflow-hidden rounded-2xl border border-white/[0.11] bg-[#101826]/85 shadow-[0_24px_60px_rgba(0,0,0,0.45)] backdrop-blur-xl">
                <div className="relative aspect-[4/4.2] w-full overflow-hidden bg-[#0B1220]">
                  <img
                    src={assetUrl('images/dr-amr-hassanain.jpg')}
                    alt="Dr. Amr A. Hassanain"
                    className="h-full w-full object-cover object-top"
                  />
                  <div
                    aria-hidden="true"
                    className="absolute inset-x-0 bottom-0 h-28"
                    style={{
                      background:
                        'linear-gradient(to top, rgba(16,24,38,1) 0%, rgba(16,24,38,0.65) 55%, transparent 100%)',
                    }}
                  />
                </div>

                <div className="relative -mt-6 px-6 pb-6 text-center">
                  <div className="inline-flex items-center gap-1.5 rounded-full border border-[#0EA5E9]/35 bg-[#080D16]/90 px-3.5 py-1 text-xs font-medium text-[#38BDF8]">
                    <span>تحت إشراف</span>
                    <span className="text-white/30">·</span>
                    <span dir="ltr">Under Supervision of</span>
                  </div>

                  <h2 dir="ltr" className="mt-3.5 text-xl font-bold tracking-tight text-[#E8EEF5] sm:text-2xl">
                    Dr. Amr A. Hassanain
                  </h2>
                  <p className="mt-1 text-sm text-[#8E9DB2]">
                    المشرف الأكاديمي على مشروع التوأم الرقمي لشبكة مياه أسيوط الجديدة
                  </p>

                  <div className="mt-5 flex items-center justify-center gap-4 border-t border-white/[0.08] pt-4 text-xs text-[#8E9DB2]">
                    <span>EPANET 2.2 PDD</span>
                    <span className="text-white/20">|</span>
                    <span>SimPy Monte Carlo</span>
                    <span className="text-white/20">|</span>
                    <span>3D GIS Twin</span>
                  </div>
                </div>
              </aside>
            </div>
          </div>
        </main>

        {/* Quiet Footer */}
        <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-white/[0.08] pt-4 text-xs text-[#6E7E95]">
          <div>
            تصميم وتشغيل هيدروليكي مبني على ملف التصميم المعتمد{' '}
            <span dir="ltr" className="font-mono-num text-[#8E9DB2]">design_v27-final.json</span>
          </div>
          <div dir="ltr">New Assiut City Water Distribution System · 3 Pressure Zones (124 / 136 / 148 m HGL)</div>
        </footer>
      </div>
    </div>
  );
};
