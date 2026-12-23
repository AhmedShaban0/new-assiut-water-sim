import React from 'react';
import { BrandLogo } from './BrandLogo';

interface LoadingScreenProps {
  /** 'initial' when opening the site; 'map' when entering the 3D/2D map workspace */
  mode?: 'initial' | 'map';
  /** Trigger graceful fade-out right before unmount */
  fadingOut?: boolean;
}

export const LoadingScreen: React.FC<LoadingScreenProps> = ({
  mode = 'initial',
  fadingOut = false,
}) => {
  const headline =
    mode === 'map'
      ? 'جارٍ تحميل الخريطة ثلاثية الأبعاد وشبكة الـ 63 منطقة...'
      : 'جارٍ تهيئة التوأم الرقمي لشبكة مياه أسيوط الجديدة...';

  const subline =
    mode === 'map'
      ? 'Loading 3D Digital Twin • EPANET & SimPy Hydraulic Engine'
      : 'Initializing New AssiutFlow Digital Twin • v27';

  return (
    <div
      dir="rtl"
      role="status"
      aria-live="polite"
      className={`fixed inset-0 z-[100] flex flex-col items-center justify-center overflow-hidden bg-[#050B1F] px-6 transition-opacity duration-500 ease-out ${
        fadingOut ? 'pointer-events-none opacity-0' : 'opacity-100'
      }`}
    >
      <style>{`
        @keyframes nafLoadBar {
          0% { transform: translateX(-100%); }
          50% { transform: translateX(0%); }
          100% { transform: translateX(100%); }
        }
        @keyframes nafLoadReveal {
          0% { opacity: 0; transform: translateY(12px) scale(0.96); }
          100% { opacity: 1; transform: translateY(0) scale(1); }
        }
        .naf-load-bar {
          animation: nafLoadBar 1.35s cubic-bezier(0.4, 0, 0.2, 1) infinite;
        }
        .naf-load-reveal {
          animation: nafLoadReveal 0.45s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        }
        @media (prefers-reduced-motion: reduce) {
          .naf-load-bar, .naf-load-reveal {
            animation: none !important;
          }
        }
      `}</style>

      {/* Ambient Nile Indigo & Desert Sand Radial Glow */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0"
        style={{
          background:
            'radial-gradient(circle at 35% 30%, rgba(34, 211, 238, 0.14) 0%, transparent 52%), radial-gradient(circle at 70% 68%, rgba(233, 201, 139, 0.12) 0%, transparent 52%), linear-gradient(145deg, #050B1F 0%, #0B1E4A 55%, #050B1F 100%)',
        }}
      />

      {/* Subtle Hydraulic Architectural Grid */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 opacity-40"
        style={{
          backgroundImage:
            'linear-gradient(rgba(56, 189, 248, 0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(56, 189, 248, 0.06) 1px, transparent 1px)',
          backgroundSize: '48px 48px',
        }}
      />

      {/* Center Animated Brand Stage */}
      <div className="naf-load-reveal relative z-10 flex flex-col items-center gap-6 text-center">
        <BrandLogo variant="full" animationMode="loop" className="h-24 sm:h-28" />

        {/* Sleek Animated Progress Track */}
        <div className="h-1 w-64 overflow-hidden rounded-full bg-white/10 sm:w-72">
          <div
            className="naf-load-bar h-full w-1/2 rounded-full"
            style={{
              background: 'linear-gradient(90deg, #0284C7 0%, #22D3EE 55%, #E9C98B 100%)',
            }}
          />
        </div>

        {/* Status Labels */}
        <div className="space-y-1.5">
          <p className="text-sm font-semibold text-[#F1F5F9]">{headline}</p>
          <p dir="ltr" className="font-mono text-xs tracking-wide text-[#94A3B8]">
            {subline}
          </p>
        </div>
      </div>
    </div>
  );
};
