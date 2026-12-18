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
      className="relative min-h-screen w-full overflow-x-hidden overflow-y-auto bg-[#0B121D] text-[#F5F2EC] selection:bg-[#0EA5E9]/30 selection:text-white"
    >
      {/* Dual-Environment Backdrop: Smooth Gradient from Nile Deep Blue (Right) -> Assiut Desert Sandstone (Left) */}
      <div aria-hidden="true" className="pointer-events-none fixed inset-0 z-0 overflow-hidden">
        {/* Real New Assiut Satellite Orthophoto */}
        <img
          src={assetUrl('geo/basemap.webp')}
          alt=""
          className="h-full w-full scale-[1.02] object-cover object-center opacity-[0.34] contrast-[1.06] saturate-[1.08]"
        />

        {/* Core Smooth Split Gradient: Previous Deep Nile Navy (#080D16) -> Current Warm Assiut Desert Charcoal/Sandstone (#1D150D) */}
        <div
          className="absolute inset-0"
          style={{
            background:
              'linear-gradient(250deg, rgba(8,14,24,0.95) 0%, rgba(10,20,34,0.88) 38%, rgba(22,19,16,0.78) 66%, rgba(33,24,15,0.68) 100%)',
          }}
        />

        {/* Dual Atmospheric Glows: Nile Hydraulic Cyan on Right + Assiut Desert Golden Sun on Left */}
        <div
          className="absolute inset-0"
          style={{
            background:
              'radial-gradient(ellipse 50% 55% at 86% 24%, rgba(14,165,233,0.16) 0%, transparent 70%), radial-gradient(ellipse 52% 58% at 16% 74%, rgba(217,155,82,0.22) 0%, transparent 72%)',
          }}
        />

        {/* Architectural New Assiut City & Eastern Desert Plateau Horizon Artwork */}
        <svg
          viewBox="0 0 1440 900"
          preserveAspectRatio="xMidYMax slice"
          className="absolute inset-0 h-full w-full"
        >
          <defs>
            <linearGradient id="nileToDesertLine" x1="100%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#38BDF8" stopOpacity="0.85" />
              <stop offset="48%" stopColor="#0EA5E9" stopOpacity="0.65" />
              <stop offset="100%" stopColor="#F97316" stopOpacity="0.85" />
            </linearGradient>
            <linearGradient id="plateauFillFar" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#C89353" stopOpacity="0.22" />
              <stop offset="55%" stopColor="#6B533B" stopOpacity="0.14" />
              <stop offset="100%" stopColor="#0E2238" stopOpacity="0.18" />
            </linearGradient>
            <linearGradient id="plateauFillNear" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#9A6B38" stopOpacity="0.30" />
              <stop offset="50%" stopColor="#261E17" stopOpacity="0.26" />
              <stop offset="100%" stopColor="#091524" stopOpacity="0.32" />
            </linearGradient>
          </defs>

          {/* Subtle Topographic Desert Elevation Contours (72m -> 120m Eastern Plateau) */}
          <path
            d="M -60 660 Q 210 615, 460 655 T 960 640 T 1500 680"
            fill="none"
            stroke="#D99B52"
            strokeOpacity="0.16"
            strokeWidth="1.1"
            strokeDasharray="5 7"
          />
          <path
            d="M -60 705 Q 260 665, 520 700 T 1040 690 T 1500 725"
            fill="none"
            stroke="#D99B52"
            strokeOpacity="0.12"
            strokeWidth="1"
          />

          {/* Far Eastern Desert Dunes & Limestone Plateau Ridge */}
          <path
            d="M 0 900 L 0 715 C 120 688, 220 676, 340 692 C 470 709, 570 672, 710 686 C 850 700, 960 732, 1120 742 C 1260 750, 1360 738, 1440 730 L 1440 900 Z"
            fill="url(#plateauFillFar)"
          />

          {/* Near Desert Terrain + New Assiut City Architectural Silhouette */}
          <path
            d="M 0 900 L 0 778 C 110 762, 210 755, 325 768 C 460 783, 600 752, 760 770 C 920 788, 1100 812, 1290 798 C 1360 793, 1405 786, 1440 782 L 1440 900 Z"
            fill="url(#plateauFillNear)"
          />

          {/* Minimalist New Assiut Landmarks along the Desert Plateau (Left-Center) */}
          <g stroke="#E5B97E" strokeOpacity="0.42" fill="#2A1F14" fillOpacity="0.48" strokeWidth="1.2">
            {/* New Assiut Iconic City Entrance Arch (بوابة مدينة أسيوط الجديدة) */}
            <path d="M 118 764 L 118 728 Q 146 706, 174 728 L 174 764" fill="none" strokeWidth="1.8" />
            <path d="M 126 764 L 126 734 Q 146 718, 166 734 L 166 764" fill="none" strokeWidth="1.1" />
            <line x1="112" y1="734" x2="180" y2="734" strokeWidth="1.2" />

            {/* Elevated Water Tower T-Z1 (برج المياه العالي 32م - سعة 2000 م³) */}
            <path d="M 238 762 L 244 714 L 258 714 L 264 762" fill="none" stroke="#38BDF8" strokeOpacity="0.65" strokeWidth="1.3" />
            <rect x="234" y="698" width="34" height="16" rx="3" fill="#0EA5E9" fillOpacity="0.22" stroke="#38BDF8" strokeOpacity="0.7" />
            <line x1="242" y1="734" x2="260" y2="734" stroke="#38BDF8" strokeOpacity="0.45" />
            <line x1="240" y1="748" x2="262" y2="748" stroke="#38BDF8" strokeOpacity="0.45" />

            {/* New Assiut University / Sphinx University Modern Campus Blocks */}
            <rect x="306" y="736" width="38" height="28" rx="1" />
            <rect x="348" y="726" width="24" height="38" rx="1" />
            <rect x="376" y="740" width="32" height="24" rx="1" />
            {/* Hayy 1-5 Residential Silhouette */}
            <rect x="438" y="744" width="18" height="22" rx="1" />
            <rect x="460" y="738" width="22" height="28" rx="1" />
            <rect x="486" y="746" width="18" height="20" rx="1" />
          </g>

          {/* Desert Palm Silhouettes near Nile Valley Edge (Right) */}
          <g stroke="#38BDF8" strokeOpacity="0.28" fill="none" strokeWidth="1.2">
            <path d="M 1295 796 Q 1298 768, 1292 748" />
            <path d="M 1292 748 Q 1278 742, 1270 752 M 1292 748 Q 1284 736, 1276 738 M 1292 748 Q 1306 740, 1315 750 M 1292 748 Q 1303 734, 1311 738" />
            <path d="M 1332 794 Q 1335 772, 1331 756" />
            <path d="M 1331 756 Q 1320 751, 1313 760 M 1331 756 Q 1342 750, 1349 759" />
          </g>

          {/* Main Hydraulic Raw-Water & Trunk Line: Nile Intake (Right Blue) -> Desert Plateau Plant -> City (Left Warm) */}
          <path
            d="M 1450 788 C 1270 778, 1140 755, 980 710 C 810 662, 650 676, 470 698 C 355 712, 295 712, 251 706"
            fill="none"
            stroke="url(#nileToDesertLine)"
            strokeWidth="2.1"
            strokeDasharray="7 6"
          />
          <circle cx="1310" cy="779" r="4.5" fill="#38BDF8" stroke="#080D16" strokeWidth="1.5" />
          <circle cx="980" cy="710" r="4.5" fill="#0EA5E9" stroke="#080D16" strokeWidth="1.5" />
          <circle cx="251" cy="706" r="4.5" fill="#F97316" stroke="#1C150E" strokeWidth="1.5" />
        </svg>
      </div>

      {/* Foreground Content */}
      <div className="relative z-10 mx-auto flex min-h-screen max-w-6xl flex-col justify-between px-6 py-7 sm:px-10 sm:py-9 lg:px-12">
        {/* Top Minimal Brand Header */}
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.10] pb-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#38BDF8]/40 bg-[#0B1929]/90 text-[#38BDF8] shadow-sm">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9">
                <path d="M12 2.7C12 2.7 5.5 10.1 5.5 14.6a6.5 6.5 0 1 0 13 0C18.5 10.1 12 2.7 12 2.7z" />
              </svg>
            </div>
            <div>
              <div className="text-sm font-bold tracking-tight text-[#F5F2EC]">
                New Assiut Water Digital Twin
              </div>
              <div className="text-xs text-[#A8B8CC]">
                منصة التوأم الرقمي والمحاكاة الهيدروليكية — مدينة أسيوط الجديدة
              </div>
            </div>
          </div>

          <div
            dir="ltr"
            className="hidden items-center gap-2 rounded-full border border-[#D99B52]/35 bg-[#1B150E]/80 px-3.5 py-1.5 text-xs text-[#E8D7BF] backdrop-blur-md sm:flex"
          >
            <span className="h-2 w-2 rounded-full bg-[#F97316]" />
            <span>27.2606°N, 31.2949°E · Eastern Desert Plateau, Assiut</span>
          </div>
        </header>

        {/* Hero Main Section */}
        <main className="my-auto py-8 lg:py-10">
          <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12 lg:gap-12">
            {/* Right Column (RTL - Nile Blue Engineering Zone): Project Title, Description & CTAs */}
            <div className="space-y-6 lg:col-span-7">
              <div className="space-y-3">
                <div className="inline-flex flex-wrap items-center gap-2 text-xs font-semibold sm:text-sm">
                  <span className="text-[#38BDF8]">نهر النيل · محطة التنقية 405 L/s</span>
                  <span className="text-white/30">←</span>
                  <span className="text-[#E8B26B]">هضبة أسيوط الجديدة الصحراوية</span>
                </div>
                <h1 className="text-3xl leading-[1.26] font-bold tracking-tight text-[#FFFFFF] sm:text-4xl lg:text-[2.7rem]">
                  التوأم الرقمي لشبكة مياه الشرب بمدينة أسيوط الجديدة
                </h1>
                <p dir="ltr" className="text-right text-sm font-medium text-[#9BB0C9] sm:text-base">
                  Hydraulic-Stochastic Digital Twin &amp; Reliability Analytics Platform
                </p>
              </div>

              <p className="max-w-[60ch] text-base leading-relaxed text-[#D8E0EA]">
                نموذج هندسي تفاعلي ثلاثي الأبعاد يربط الشبكة الفعلية لمدينة أسيوط الجديدة — من المأخذ
                النيلي الشرقي وخط المياه العكرة (<span dir="ltr" className="font-mono-num font-semibold text-[#FFFFFF]">22 km</span>) صعوداً إلى الهضبة الشرقية ومحطة التنقية (<span dir="ltr" className="font-mono-num font-semibold text-[#FFFFFF]">{plantLs} L/s</span>) حتى الـ{' '}
                <span dir="ltr" className="font-mono-num font-semibold text-[#FFFFFF]">{areaCount}</span> منطقة سكنية — بمحاكاة هيدروليكية حقيقية (<span dir="ltr">WNTR / EPANET 2.2</span>) ومحاكاة أعطال وصيانة (<span dir="ltr">SimPy</span>).
              </p>

              {/* New Assiut City Identity & Desert Environment Tags */}
              <div className="flex flex-wrap items-center gap-2 pt-0.5 text-xs">
                <span className="inline-flex items-center gap-1.5 rounded-lg border border-[#38BDF8]/30 bg-[#0D1E32]/80 px-3 py-1.5 text-[#BAE6FD]">
                  <span className="h-1.5 w-1.5 rounded-full bg-[#38BDF8]" />
                  المأخذ النيلي الشرقي · 22 كم
                </span>
                <span className="inline-flex items-center gap-1.5 rounded-lg border border-[#D99B52]/35 bg-[#221910]/80 px-3 py-1.5 text-[#F1D5AE]">
                  <span className="h-1.5 w-1.5 rounded-full bg-[#D99B52]" />
                  هضبة صحراوية · منسوب 72–120 م
                </span>
                <span className="inline-flex items-center gap-1.5 rounded-lg border border-[#F97316]/35 bg-[#24160D]/80 px-3 py-1.5 text-[#FED7AA]">
                  <span className="h-1.5 w-1.5 rounded-full bg-[#F97316]" />
                  الأحياء 1–5 · الرحاب · الجامعة الأهلية وسفنكس
                </span>
              </div>

              {/* Primary & Secondary Actions */}
              <div className="flex flex-wrap items-center gap-3.5 pt-2">
                <button
                  type="button"
                  onClick={() => onEnterApp('operations')}
                  className="inline-flex cursor-pointer items-center justify-center gap-2.5 rounded-xl bg-gradient-to-l from-[#0EA5E9] to-[#0284C7] px-7 py-3.5 text-sm font-bold text-[#FFFFFF] shadow-[0_10px_28px_rgba(14,165,233,0.34)] transition hover:brightness-110 focus:outline-none focus:ring-2 focus:ring-[#38BDF8] focus:ring-offset-2 focus:ring-offset-[#0B121D] sm:text-base"
                >
                  <span>الدخول إلى التوأم الرقمي والخريطة</span>
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
                    <path d="M15 18l-6-6 6-6" />
                  </svg>
                </button>

                <button
                  type="button"
                  onClick={() => onEnterApp('dashboard')}
                  className="inline-flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-[#D99B52]/50 bg-[#1B150E]/85 px-5 py-3.5 text-sm font-semibold text-[#F5E6D0] backdrop-blur-md transition hover:border-[#E8B26B] hover:bg-[#261D13] focus:outline-none focus:ring-2 focus:ring-[#D99B52]/60 sm:text-base"
                >
                  <span>فتح لوحة التحليلات الهندسية</span>
                </button>
              </div>

              {/* Ground-Truth Engineering Strip blending Nile Blue & Desert Sandstone accents */}
              <div className="grid grid-cols-2 gap-3 pt-3 sm:grid-cols-4">
                <div className="rounded-xl border border-[#38BDF8]/20 bg-[#0D1726]/82 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#FFFFFF]">
                    {fmtInt(pop)}
                  </div>
                  <div className="mt-0.5 text-xs text-[#9BB0C9]">نسمة مخدومة</div>
                </div>
                <div className="rounded-xl border border-[#38BDF8]/20 bg-[#0F1824]/82 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#38BDF8]">
                    {plantLs} L/s
                  </div>
                  <div className="mt-0.5 text-xs text-[#9BB0C9]">طاقة محطة التنقية</div>
                </div>
                <div className="rounded-xl border border-[#D99B52]/25 bg-[#1B1611]/82 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#FFFFFF]">
                    {areaCount}
                  </div>
                  <div className="mt-0.5 text-xs text-[#CCB9A0]">منطقة فعلية بالمدينة</div>
                </div>
                <div className="rounded-xl border border-[#D99B52]/25 bg-[#1E1710]/82 px-3.5 py-3 backdrop-blur-md">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#E8B26B]">
                    {fmtInt(activeStorageM3)} m³
                  </div>
                  <div className="mt-0.5 text-xs text-[#CCB9A0]">تخزين فعّال (5 خزانات)</div>
                </div>
              </div>
            </div>

            {/* Left Column (RTL - Warm Assiut Desert Sandstone Zone): Academic Supervision Card */}
            <div className="lg:col-span-5">
              <aside className="mx-auto max-w-sm overflow-hidden rounded-2xl border border-[#D99B52]/40 bg-gradient-to-b from-[#171B22]/92 via-[#191613]/94 to-[#20170F]/95 shadow-[0_24px_64px_rgba(0,0,0,0.58)] backdrop-blur-xl">
                <div className="relative aspect-[4/4.2] w-full overflow-hidden bg-[#171512]">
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
                        'linear-gradient(to top, rgba(25,22,19,1) 0%, rgba(25,22,19,0.68) 55%, transparent 100%)',
                    }}
                  />
                </div>

                <div className="relative -mt-6 px-6 pb-6 text-center">
                  <div className="inline-flex items-center gap-1.5 rounded-full border border-[#D99B52]/45 bg-[#12100E]/95 px-3.5 py-1 text-xs font-semibold text-[#E8B26B]">
                    <span>تحت إشراف</span>
                    <span className="text-white/30">·</span>
                    <span dir="ltr">Under Supervision of</span>
                  </div>

                  <h2 dir="ltr" className="mt-3.5 text-xl font-bold tracking-tight text-[#FFFFFF] sm:text-2xl">
                    Dr. Amr A. Hassanain
                  </h2>
                  <p className="mt-1 text-sm text-[#CBBBA4]">
                    المشرف الأكاديمي على مشروع التوأم الرقمي لشبكة مياه أسيوط الجديدة
                  </p>

                  {/* Hydraulic Elevation Zones Strip (Nile Blue -> Desert Amber -> High Plateau Gold) */}
                  <div className="mt-5 flex items-center justify-center gap-3.5 border-t border-[#E5D5BE]/15 pt-4 text-xs text-[#CBBBA4]">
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
        <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-white/[0.10] pt-4 text-xs text-[#B6B0A4]">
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
