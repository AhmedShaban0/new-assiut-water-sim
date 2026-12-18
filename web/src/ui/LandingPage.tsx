import React, { useEffect, useRef, useState } from 'react';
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

  const [enteringMode, setEnteringMode] = useState<null | 'operations' | 'dashboard'>(null);
  const timerRef = useRef<number | null>(null);

  useEffect(() => {
    return () => {
      if (timerRef.current !== null) {
        window.clearTimeout(timerRef.current);
      }
    };
  }, []);

  const triggerEnter = (target: 'operations' | 'dashboard') => {
    if (enteringMode) return;
    setEnteringMode(target);
    const delayMs = target === 'operations' ? 760 : 280;
    timerRef.current = window.setTimeout(() => {
      onEnterApp(target);
    }, delayMs);
  };

  const isZoomingMap = enteringMode === 'operations';
  const isFadingOut = enteringMode !== null;

  return (
    <div
      dir="rtl"
      lang="ar"
      className="relative min-h-screen w-full overflow-x-hidden overflow-y-auto bg-[#0B121D] text-[#F5F2EC] selection:bg-[#0EA5E9]/30 selection:text-white"
    >
      {/* Scoped Keyframe Animations (respects prefers-reduced-motion) */}
      <style>{`
        @keyframes landingFadeUp {
          0% { opacity: 0; transform: translateY(18px); }
          100% { opacity: 1; transform: translateY(0); }
        }
        @keyframes landingCardReveal {
          0% { opacity: 0; transform: translateY(22px) scale(0.975); }
          100% { opacity: 1; transform: translateY(0) scale(1); }
        }
        @keyframes waterFlowDash {
          0% { stroke-dashoffset: 0; }
          100% { stroke-dashoffset: -52; }
        }
        @keyframes nodePulseRing {
          0% { r: 5; opacity: 0.75; }
          100% { r: 17; opacity: 0; }
        }
        @keyframes mapAmbientDrift {
          0% { transform: scale(1.02) translate3d(0px, 0px, 0); }
          50% { transform: scale(1.065) translate3d(-10px, -6px, 0); }
          100% { transform: scale(1.02) translate3d(0px, 0px, 0); }
        }
        @keyframes ctaSheen {
          0% { transform: translateX(140%) skewX(-20deg); }
          100% { transform: translateX(-240%) skewX(-20deg); }
        }
        .lp-anim-up {
          opacity: 0;
          animation: landingFadeUp 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        }
        .lp-anim-card {
          opacity: 0;
          animation: landingCardReveal 0.78s cubic-bezier(0.22, 1, 0.36, 1) 0.2s forwards;
        }
        .lp-water-flow {
          animation: waterFlowDash 2.2s linear infinite;
        }
        .lp-node-pulse {
          animation: nodePulseRing 2.6s cubic-bezier(0.2, 0.7, 0.3, 1) infinite;
        }
        .lp-map-drift {
          animation: mapAmbientDrift 28s ease-in-out infinite;
        }
        .lp-cta-sheen::after {
          content: "";
          position: absolute;
          inset: 0;
          width: 45%;
          background: linear-gradient(90deg, transparent, rgba(255,255,255,0.28), transparent);
          animation: ctaSheen 3.6s ease-in-out infinite;
          pointer-events: none;
        }
        @media (prefers-reduced-motion: reduce) {
          .lp-anim-up, .lp-anim-card, .lp-water-flow, .lp-node-pulse, .lp-map-drift, .lp-cta-sheen::after {
            animation: none !important;
            opacity: 1 !important;
            transform: none !important;
          }
        }
      `}</style>

      {/* Dual-Environment Backdrop: Smooth Gradient from Nile Deep Blue (Right) -> Assiut Desert Sandstone (Left) */}
      <div aria-hidden="true" className="pointer-events-none fixed inset-0 z-0 overflow-hidden">
        {/* Real New Assiut Satellite Orthophoto — zooms smoothly into the city on clicking Enter */}
        <img
          src={assetUrl('geo/basemap.webp')}
          alt=""
          className={`h-full w-full object-cover object-center transition-all duration-[760ms] ease-[cubic-bezier(0.22,1,0.36,1)] ${
            isZoomingMap
              ? 'scale-[2.25] opacity-95 brightness-110 contrast-110 saturate-115'
              : 'lp-map-drift opacity-[0.36] contrast-[1.06] saturate-[1.08]'
          }`}
        />

        {/* Core Smooth Split Gradient: Deep Nile Navy (#080D16) -> Warm Assiut Desert Sandstone (#1D150D) */}
        <div
          className={`absolute inset-0 transition-opacity duration-500 ease-out ${
            isZoomingMap ? 'opacity-10' : 'opacity-100'
          }`}
          style={{
            background:
              'linear-gradient(250deg, rgba(8,14,24,0.95) 0%, rgba(10,20,34,0.88) 38%, rgba(22,19,16,0.78) 66%, rgba(33,24,15,0.68) 100%)',
          }}
        />

        {/* Dual Atmospheric Glows: Nile Hydraulic Cyan on Right + Assiut Desert Golden Sun on Left */}
        <div
          className={`absolute inset-0 transition-opacity duration-500 ease-out ${
            isZoomingMap ? 'opacity-0' : 'opacity-100'
          }`}
          style={{
            background:
              'radial-gradient(ellipse 50% 55% at 86% 24%, rgba(14,165,233,0.16) 0%, transparent 70%), radial-gradient(ellipse 52% 58% at 16% 74%, rgba(217,155,82,0.22) 0%, transparent 72%)',
          }}
        />

        {/* Architectural New Assiut City & Eastern Desert Plateau Horizon Artwork */}
        <svg
          viewBox="0 0 1440 900"
          preserveAspectRatio="xMidYMax slice"
          className={`absolute inset-0 h-full w-full transition-all duration-500 ease-out ${
            isZoomingMap ? 'scale-110 opacity-0' : 'scale-100 opacity-100'
          }`}
        >
          <defs>
            <linearGradient id="nileToDesertLine" x1="100%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#38BDF8" stopOpacity="0.92" />
              <stop offset="48%" stopColor="#0EA5E9" stopOpacity="0.72" />
              <stop offset="100%" stopColor="#F97316" stopOpacity="0.92" />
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
          <g stroke="#E5B97E" strokeOpacity="0.44" fill="#2A1F14" fillOpacity="0.48" strokeWidth="1.2">
            {/* New Assiut Iconic City Entrance Arch */}
            <path d="M 118 764 L 118 728 Q 146 706, 174 728 L 174 764" fill="none" strokeWidth="1.8" />
            <path d="M 126 764 L 126 734 Q 146 718, 166 734 L 166 764" fill="none" strokeWidth="1.1" />
            <line x1="112" y1="734" x2="180" y2="734" strokeWidth="1.2" />

            {/* Elevated Water Tower T-Z1 */}
            <path d="M 238 762 L 244 714 L 258 714 L 264 762" fill="none" stroke="#38BDF8" strokeOpacity="0.65" strokeWidth="1.3" />
            <rect x="234" y="698" width="34" height="16" rx="3" fill="#0EA5E9" fillOpacity="0.24" stroke="#38BDF8" strokeOpacity="0.72" />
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
          <g stroke="#38BDF8" strokeOpacity="0.30" fill="none" strokeWidth="1.2">
            <path d="M 1295 796 Q 1298 768, 1292 748" />
            <path d="M 1292 748 Q 1278 742, 1270 752 M 1292 748 Q 1284 736, 1276 738 M 1292 748 Q 1306 740, 1315 750 M 1292 748 Q 1303 734, 1311 738" />
            <path d="M 1332 794 Q 1335 772, 1331 756" />
            <path d="M 1331 756 Q 1320 751, 1313 760 M 1331 756 Q 1342 750, 1349 759" />
          </g>

          {/* Animated Flowing Hydraulic Line: Nile Intake -> Plant -> City Elevated Tower */}
          <path
            d="M 1450 788 C 1270 778, 1140 755, 980 710 C 810 662, 650 676, 470 698 C 355 712, 295 712, 251 706"
            fill="none"
            stroke="url(#nileToDesertLine)"
            strokeWidth="2.3"
            strokeDasharray="7 6"
            className="lp-water-flow"
          />

          {/* Pulsing Hydraulic Nodes */}
          <circle cx="1310" cy="779" r="5" fill="none" stroke="#38BDF8" strokeWidth="1.5" className="lp-node-pulse" />
          <circle cx="1310" cy="779" r="4.5" fill="#38BDF8" stroke="#080D16" strokeWidth="1.5" />

          <circle
            cx="980"
            cy="710"
            r="5"
            fill="none"
            stroke="#0EA5E9"
            strokeWidth="1.5"
            className="lp-node-pulse"
            style={{ animationDelay: '0.8s' }}
          />
          <circle cx="980" cy="710" r="4.5" fill="#0EA5E9" stroke="#080D16" strokeWidth="1.5" />

          <circle
            cx="251"
            cy="706"
            r="5"
            fill="none"
            stroke="#F97316"
            strokeWidth="1.5"
            className="lp-node-pulse"
            style={{ animationDelay: '1.6s' }}
          />
          <circle cx="251" cy="706" r="4.5" fill="#F97316" stroke="#1C150E" strokeWidth="1.5" />
        </svg>

        {/* Subtle Center Crosshair Focus Ring during Map Zoom-In */}
        {isZoomingMap && (
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="h-24 w-24 animate-ping rounded-full border border-[#38BDF8]/70 bg-[#0EA5E9]/10" />
          </div>
        )}
      </div>

      {/* Foreground Content — fades smoothly outward when zooming into the map */}
      <div
        className={`relative z-10 mx-auto flex min-h-screen max-w-6xl flex-col justify-between px-6 py-7 transition-all duration-[420ms] ease-out sm:px-10 sm:py-9 lg:px-12 ${
          isFadingOut ? 'pointer-events-none scale-[0.97] opacity-0' : 'scale-100 opacity-100'
        }`}
      >
        {/* Top Minimal Brand Header */}
        <header
          className="lp-anim-up flex flex-wrap items-center justify-between gap-4 border-b border-white/[0.10] pb-5"
          style={{ animationDelay: '0.04s' }}
        >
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
            <span className="h-2 w-2 animate-pulse rounded-full bg-[#F97316]" />
            <span>27.2606°N, 31.2949°E · Eastern Desert Plateau, Assiut</span>
          </div>
        </header>

        {/* Hero Main Section */}
        <main className="my-auto py-8 lg:py-10">
          <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-12 lg:gap-12">
            {/* Right Column (RTL - Nile Blue Engineering Zone): Project Title, Description & CTAs */}
            <div className="space-y-6 lg:col-span-7">
              <div className="lp-anim-up space-y-3" style={{ animationDelay: '0.12s' }}>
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

              <p
                className="lp-anim-up max-w-[60ch] text-base leading-relaxed text-[#D8E0EA]"
                style={{ animationDelay: '0.20s' }}
              >
                نموذج هندسي تفاعلي ثلاثي الأبعاد يربط الشبكة الفعلية لمدينة أسيوط الجديدة — من المأخذ
                النيلي الشرقي وخط المياه العكرة (<span dir="ltr" className="font-mono-num font-semibold text-[#FFFFFF]">22 km</span>) صعوداً إلى الهضبة الشرقية ومحطة التنقية (<span dir="ltr" className="font-mono-num font-semibold text-[#FFFFFF]">{plantLs} L/s</span>) حتى الـ{' '}
                <span dir="ltr" className="font-mono-num font-semibold text-[#FFFFFF]">{areaCount}</span> منطقة سكنية — بمحاكاة هيدروليكية حقيقية (<span dir="ltr">WNTR / EPANET 2.2</span>) ومحاكاة أعطال وصيانة (<span dir="ltr">SimPy</span>).
              </p>

              {/* New Assiut City Identity & Desert Environment Tags */}
              <div
                className="lp-anim-up flex flex-wrap items-center gap-2 pt-0.5 text-xs"
                style={{ animationDelay: '0.28s' }}
              >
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
              <div
                className="lp-anim-up flex flex-wrap items-center gap-3.5 pt-2"
                style={{ animationDelay: '0.36s' }}
              >
                <button
                  type="button"
                  onClick={() => triggerEnter('operations')}
                  className="lp-cta-sheen group relative inline-flex cursor-pointer items-center justify-center gap-2.5 overflow-hidden rounded-xl bg-gradient-to-l from-[#0EA5E9] to-[#0284C7] px-7 py-3.5 text-sm font-bold text-[#FFFFFF] shadow-[0_10px_28px_rgba(14,165,233,0.34)] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_14px_34px_rgba(14,165,233,0.48)] focus:outline-none focus:ring-2 focus:ring-[#38BDF8] focus:ring-offset-2 focus:ring-offset-[#0B121D] sm:text-base"
                >
                  <span>الدخول إلى التوأم الرقمي والخريطة</span>
                  <svg
                    width="18"
                    height="18"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.2"
                    className="transition-transform duration-200 group-hover:-translate-x-1"
                  >
                    <path d="M15 18l-6-6 6-6" />
                  </svg>
                </button>

                <button
                  type="button"
                  onClick={() => triggerEnter('dashboard')}
                  className="inline-flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-[#D99B52]/50 bg-[#1B150E]/85 px-5 py-3.5 text-sm font-semibold text-[#F5E6D0] backdrop-blur-md transition-all duration-200 hover:-translate-y-0.5 hover:border-[#E8B26B] hover:bg-[#261D13] focus:outline-none focus:ring-2 focus:ring-[#D99B52]/60 sm:text-base"
                >
                  <span>فتح لوحة التحليلات الهندسية</span>
                </button>
              </div>

              {/* Ground-Truth Engineering Strip blending Nile Blue & Desert Sandstone accents */}
              <div
                className="lp-anim-up grid grid-cols-2 gap-3 pt-3 sm:grid-cols-4"
                style={{ animationDelay: '0.44s' }}
              >
                <div className="rounded-xl border border-[#38BDF8]/20 bg-[#0D1726]/82 px-3.5 py-3 backdrop-blur-md transition hover:border-[#38BDF8]/45">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#FFFFFF]">
                    {fmtInt(pop)}
                  </div>
                  <div className="mt-0.5 text-xs text-[#9BB0C9]">نسمة مخدومة</div>
                </div>
                <div className="rounded-xl border border-[#38BDF8]/20 bg-[#0F1824]/82 px-3.5 py-3 backdrop-blur-md transition hover:border-[#38BDF8]/45">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#38BDF8]">
                    {plantLs} L/s
                  </div>
                  <div className="mt-0.5 text-xs text-[#9BB0C9]">طاقة محطة التنقية</div>
                </div>
                <div className="rounded-xl border border-[#D99B52]/25 bg-[#1B1611]/82 px-3.5 py-3 backdrop-blur-md transition hover:border-[#D99B52]/50">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#FFFFFF]">
                    {areaCount}
                  </div>
                  <div className="mt-0.5 text-xs text-[#CCB9A0]">منطقة فعلية بالمدينة</div>
                </div>
                <div className="rounded-xl border border-[#D99B52]/25 bg-[#1E1710]/82 px-3.5 py-3 backdrop-blur-md transition hover:border-[#D99B52]/50">
                  <div dir="ltr" className="font-mono-num text-right text-lg font-bold text-[#E8B26B]">
                    {fmtInt(activeStorageM3)} m³
                  </div>
                  <div className="mt-0.5 text-xs text-[#CCB9A0]">تخزين فعّال (5 خزانات)</div>
                </div>
              </div>
            </div>

            {/* Left Column (RTL): Academic Supervision Portrait Card (Exact Navy-Cyan Style) */}
            <div className="lg:col-span-5">
              <aside className="lp-anim-card mx-auto max-w-sm overflow-hidden rounded-2xl border border-white/[0.11] bg-[#101826]/85 shadow-[0_24px_60px_rgba(0,0,0,0.45)] backdrop-blur-xl transition-transform duration-300 hover:-translate-y-1">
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
        <footer
          className="lp-anim-up flex flex-wrap items-center justify-between gap-2 border-t border-white/[0.10] pt-4 text-xs text-[#B6B0A4]"
          style={{ animationDelay: '0.50s' }}
        >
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
