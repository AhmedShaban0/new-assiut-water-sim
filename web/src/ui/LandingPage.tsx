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
      className="relative min-h-screen w-full overflow-x-hidden overflow-y-auto bg-[#11100E] text-[#F5F2EC] selection:bg-[#D99B52]/30 selection:text-white"
    >
      {/* Real New Assiut City Satellite Orthophoto — clearly visible with warm Upper Egypt tones */}
      <div aria-hidden="true" className="pointer-events-none fixed inset-0 z-0 overflow-hidden">
        <img
          src={assetUrl('geo/basemap.webp')}
          alt=""
          className="h-full w-full scale-[1.02] object-cover object-center opacity-[0.46] contrast-[1.06] saturate-[1.12]"
        />
        {/* Warm charcoal directional scrim: deep neutral charcoal behind reading copy (right), open map view on left */}
        <div
          className="absolute inset-0"
          style={{
            background:
              'linear-gradient(258deg, rgba(17,16,14,0.95) 0%, rgba(17,16,14,0.84) 45%, rgba(17,16,14,0.46) 100%)',
          }}
        />
        {/* Subtle bottom vignette to anchor footer */}
        <div
          className="absolute inset-0"
          style={{
            background:
              'linear-gradient(to top, rgba(17,16,14,0.88) 0%, transparent 32%, rgba(17,16,14,0.55) 100%)',
          }}
        />
        {/* Real Map Network Trace Overlay: M500/H900 warm orange trunks + Nile blue feeder branch */}
        <svg
          viewBox="0 0 1440 900"
          preserveAspectRatio="xMidYMid slice"
          className="absolute inset-0 h-full w-full opacity-[0.34]"
        >
          {/* Main M500 / H900 Trunk (warm orange matching TwinCanvas map lines) */}
          <path
            d="M -30 710 C 170 640, 290 520, 450 475 C 620 426, 780 430, 990 350 C 1180 280, 1310 215, 1480 185"
            fill="none"
            stroke="#F97316"
            strokeWidth="2"
            strokeDasharray="8 6"
          />
          {/* Nile Raw Water & Zone-1 Blue Feeder */}
          <path
            d="M 450 475 C 530 375, 640 285, 810 225"
            fill="none"
            stroke="#38BDF8"
            strokeWidth="1.6"
          />
          <path
            d="M 450 475 C 505 575, 610 655, 765 715"
            fill="none"
            stroke="#D99B52"
            strokeWidth="1.5"
          />
          <circle cx="450" cy="475" r="5.5" fill="#F97316" stroke="#11100E" strokeWidth="2" />
          <circle cx="810" cy="225" r="4.5" fill="#38BDF8" stroke="#11100E" strokeWidth="1.5" />
          <circle cx="990" cy="350" r="4.5" fill="#F97316" stroke="#11100E" strokeWidth="1.5" />
          <circle cx="765" cy="715" r="4.5" fill="#D99B52" stroke="#11100E" strokeWidth="1.5" />
        </svg>
      </div>

      {/* Foreground Content */}
      <div className="relative z-10 mx-auto flex min-h-screen max-w-6xl flex-col justify-between px-6 py-7 sm:px-10 sm:py-9 lg:px-12">
        {/* Top Minimal Brand Header */}
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-[#E5D5BE]/15 pb-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#D99B52]/45 bg-[#1B1815]/90 text-[#38BDF8] shadow-sm">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9">
                <path d="M12 2.7C12 2.7 5.5 10.1 5.5 14.6a6.5 6.5 0 1 0 13 0C18.5 10.1 12 2.7 12 2.7z" />
              </svg>
            </div>
            <div>
              <div className="text-sm font-bold tracking-tight text-[#F5F2EC]">
                New Assiut Water Digital Twin
              </div>
              <div className="text-xs text-[#C7B9A5]">
                منصة التوأم الرقمي والمحاكاة الهيدروليكية — مدينة أسيوط الجديدة
              </div>
            </div>
          </div>

          <div
            dir="ltr"
            className="hidden items-center gap-2 rounded-full border border-[#D99B52]/30 bg-[#171512]/85 px-3.5 py-1.5 text-xs text-[#E5D5BE] backdrop-blur-md sm:flex"
          >
            <span className="h-2 w-2 rounded-full bg-[#F97316]" />
            <span>27.2606°N, 31.2949°E · New Assiut City, Upper Egypt</span>
          </div>
        </header>

        {/* Hero Main Section */}
        <main className="my-auto py-10 lg:py-12">
          <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12 lg:gap-12">
            {/* Right Column (RTL): Project Identity, Description & Entry CTAs */}
            <div className="space-y-6 lg:col-span-7">
              <div className="space-y-3">
                <p className="inline-flex items-center gap-2 text-sm font-semibold text-[#E8B26B]">
                  <span className="h-1.5 w-1.5 rounded-full bg-[#F97316]" />
                  <span>مشروع تخرج هندسي · مدينة أسيوط الجديدة</span>
                </p>
                <h1 className="text-3xl leading-[1.26] font-bold tracking-tight text-[#FFFFFF] sm:text-4xl lg:text-[2.75rem]">
                  التوأم الرقمي لشبكة مياه الشرب بمدينة أسيوط الجديدة
                </h1>
                <p dir="ltr" className="text-right text-sm font-medium text-[#C7B9A5] sm:text-base">
                  Hydraulic-Stochastic Digital Twin &amp; Reliability Analytics Platform
                </p>
              </div>

              <p className="max-w-[60ch] text-base leading-relaxed text-[#E3DDD3]">
                نموذج هندسي تفاعلي ثلاثي الأبعاد يربط الشبكة الفعلية لمدينة أسيوط الجديدة — من المأخذ
                النيلي ومحطة التنقية (<span dir="ltr" className="font-mono-num font-semibold text-[#FFFFFF]">{plantLs} L/s</span>) حتى الخزانات والمضخات والـ{' '}
                <span dir="ltr" className="font-mono-num font-semibold text-[#FFFFFF]">{areaCount}</span> منطقة سكنية — بمحاكاة هيدروليكية حقيقية (WNTR / EPANET 2.2) ومحاكاة أعطال وصيانة عشوائية (SimPy) لاختبار الاعتمادية وسيناريوهات الكسور والنمو السكاني.
              </p>

              {/* Primary & Secondary Actions */}
              <div className="flex flex-wrap items-center gap-3.5 pt-2">
                <button
                  type="button"
                  onClick={() => onEnterApp('operations')}
                  className="inline-flex cursor-pointer items-center justify-center gap-2.5 rounded-xl bg-[#0EA5E9] px-7 py-3.5 text-sm font-bold text-[#FFFFFF] shadow-[0_10px_28px_rgba(14,165,233,0.34)] transition hover:bg-[#0284C7] focus:outline-none focus:ring-2 focus:ring-[#38BDF8] focus:ring-offset-2 focus:ring-offset-[#11100E] sm:text-base"
                >
                  <span>الدخول إلى التوأم الرقمي والخريطة</span>
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
                    <path d="M15 18l-6-6 6-6" />
                  </svg>
                </button>

                <button
                  type="button"
                  onClick={() => onEnterApp('dashboard')}
                  className="inline-flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-[#D99B52]/45 bg-[#1B1815]/90 px-5 py-3.5 text-sm font-semibold text-[#F5F2EC] backdrop-blur-md transition hover:border-[#E8B26B] hover:bg-[#26211C] focus:outline-none focus:ring-2 focus:ring-[#D99B52]/60 sm:text-base"
                >
                  <span>فتح لوحة التحليلات الهندسية</span>
                </button>
              </div>

              {/* Ground-Truth Engineering Strip with Warm Sandstone / Map Accents */}
              <div className="grid grid-cols-2 gap-3 pt-4 sm:grid-cols-4">
                <div className="rounded-xl border border-[#E5D5BE]/15 bg-[#181613]/88 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#FFFFFF]">
                    {fmtInt(pop)}
                  </div>
                  <div className="mt-0.5 text-xs text-[#C7B9A5]">نسمة مخدومة</div>
                </div>
                <div className="rounded-xl border border-[#E5D5BE]/15 bg-[#181613]/88 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#FFFFFF]">
                    {areaCount}
                  </div>
                  <div className="mt-0.5 text-xs text-[#C7B9A5]">منطقة فعلية بالمدينة</div>
                </div>
                <div className="rounded-xl border border-[#E5D5BE]/15 bg-[#181613]/88 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#38BDF8]">
                    {plantLs} L/s
                  </div>
                  <div className="mt-0.5 text-xs text-[#C7B9A5]">طاقة محطة التنقية</div>
                </div>
                <div className="rounded-xl border border-[#E5D5BE]/15 bg-[#181613]/88 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#E8B26B]">
                    {fmtInt(activeStorageM3)} m³
                  </div>
                  <div className="mt-0.5 text-xs text-[#C7B9A5]">تخزين فعّال (5 خزانات)</div>
                </div>
              </div>
            </div>

            {/* Left Column (RTL): Academic Supervision Portrait Card + City Map Inset */}
            <div className="lg:col-span-5">
              <aside className="mx-auto max-w-sm overflow-hidden rounded-2xl border border-[#D99B52]/35 bg-[#171512]/92 shadow-[0_24px_64px_rgba(0,0,0,0.58)] backdrop-blur-xl">
                <div className="relative aspect-[4/4.2] w-full overflow-hidden bg-[#1D1A16]">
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
                        'linear-gradient(to top, rgba(23,21,18,1) 0%, rgba(23,21,18,0.68) 55%, transparent 100%)',
                    }}
                  />
                </div>

                <div className="relative -mt-6 px-6 pb-6 text-center">
                  <div className="inline-flex items-center gap-1.5 rounded-full border border-[#D99B52]/45 bg-[#11100E]/95 px-3.5 py-1 text-xs font-semibold text-[#E8B26B]">
                    <span>تحت إشراف</span>
                    <span className="text-white/30">·</span>
                    <span dir="ltr">Under Supervision of</span>
                  </div>

                  <h2 dir="ltr" className="mt-3.5 text-xl font-bold tracking-tight text-[#FFFFFF] sm:text-2xl">
                    Dr. Amr A. Hassanain
                  </h2>
                  <p className="mt-1 text-sm text-[#C7B9A5]">
                    المشرف الأكاديمي على مشروع التوأم الرقمي لشبكة مياه أسيوط الجديدة
                  </p>

                  {/* Map Zone Palette Legend Strip (matches real map zones & trunks) */}
                  <div className="mt-5 flex items-center justify-center gap-3.5 border-t border-[#E5D5BE]/15 pt-4 text-xs text-[#C7B9A5]">
                    <span className="inline-flex items-center gap-1.5">
                      <span className="h-2 w-2 rounded-full bg-[#38BDF8]" />
                      <span>Z1 · 124m</span>
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <span className="h-2 w-2 rounded-full bg-[#F97316]" />
                      <span>Z2 · 136m</span>
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <span className="h-2 w-2 rounded-full bg-[#E8B26B]" />
                      <span>Z3 · 148m</span>
                    </span>
                  </div>
                </div>
              </aside>
            </div>
          </div>
        </main>

        {/* Quiet Footer */}
        <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-[#E5D5BE]/15 pt-4 text-xs text-[#B0A28E]">
          <div>
            تصميم وتشغيل هيدروليكي مبني على ملف التصميم المعتمد{' '}
            <span dir="ltr" className="font-mono-num text-[#E5D5BE]">design_v27-final.json</span>
          </div>
          <div dir="ltr">New Assiut City Water Distribution System · EPANET 2.2 PDD + SimPy</div>
        </footer>
      </div>
    </div>
  );
};
