import React, { useId } from 'react';

interface BrandLogoProps {
  /** 'icon' renders the standalone hexagon+droplet mark; 'full' renders Icon + New AssiutFlow + TWIN pill */
  variant?: 'icon' | 'full';
  /** 'reveal' draws in smoothly once and rests cleanly; 'loop' replays continuously (for Loading Screen); 'none' is static */
  animationMode?: 'reveal' | 'loop' | 'none';
  /** Optional className to control height/width */
  className?: string;
}

export const BrandLogo: React.FC<BrandLogoProps> = ({
  variant = 'full',
  animationMode = 'reveal',
  className = '',
}) => {
  const uid = useId().replace(/:/g, '');
  const fId = `naf_f_${uid}`;
  const eId = `naf_e_${uid}`;
  const dId = `naf_d_${uid}`;
  const flId = `naf_fl_${uid}`;
  const pId = `naf_p_${uid}`;
  const dropClipId = `naf_dc_${uid}`;

  const isFull = variant === 'full';
  const viewBox = isFull ? '0 0 448 120' : '0 0 128 128';
  const isLoop = animationMode === 'loop';
  const isAnim = animationMode !== 'none';

  return (
    <span className={`inline-flex items-center select-none ${className}`} dir="ltr">
      <style>{`
        /* ===== ONE-SHOT REVEAL (Header & Landing Page) ===== */
        @keyframes nafDrawFront {
          0% { stroke-dashoffset: 102; opacity: 0.2; }
          10% { opacity: 1; }
          100% { stroke-dashoffset: 0; opacity: 1; }
        }
        @keyframes nafDrawEcho {
          0% { stroke-dashoffset: 102; opacity: 0; transform: translate(-8px, 0); }
          15% { opacity: 1; }
          100% { stroke-dashoffset: 0; opacity: 1; transform: translate(0, 0); }
        }
        @keyframes nafDrawRibs {
          0% { stroke-dashoffset: 102; opacity: 0; }
          100% { stroke-dashoffset: 0; opacity: 0.34; }
        }
        @keyframes nafDropFill {
          0% { transform: translateY(58px); }
          100% { transform: translateY(0px); }
        }
        @keyframes nafDropPop {
          0% { opacity: 0; transform: scale(0.84); }
          70% { opacity: 1; transform: scale(1.04); }
          100% { opacity: 1; transform: scale(1); }
        }
        @keyframes nafTextSlide {
          0% { opacity: 0; transform: translateX(-14px); }
          100% { opacity: 1; transform: translateX(0); }
        }
        @keyframes nafPillPop {
          0% { opacity: 0; transform: scale(0.6) translateY(6px); }
          72% { opacity: 1; transform: scale(1.08) translateY(0); }
          100% { opacity: 1; transform: scale(1) translateY(0); }
        }

        /* ===== SEAMLESS LOOP (Loading Screen) — 2.4s cycle ===== */
        @keyframes nafLoopFront {
          0%, 4% { stroke-dashoffset: 102; opacity: 0; }
          8% { opacity: 1; }
          36%, 86% { stroke-dashoffset: 0; opacity: 1; }
          96%, 100% { stroke-dashoffset: 0; opacity: 0; }
        }
        @keyframes nafLoopEcho {
          0%, 16% { stroke-dashoffset: 102; opacity: 0; transform: translate(-8px, 0); }
          22% { opacity: 1; }
          48%, 86% { stroke-dashoffset: 0; opacity: 1; transform: translate(0, 0); }
          96%, 100% { stroke-dashoffset: 0; opacity: 0; transform: translate(0, 0); }
        }
        @keyframes nafLoopRibs {
          0%, 24% { stroke-dashoffset: 102; opacity: 0; }
          48%, 86% { stroke-dashoffset: 0; opacity: 0.36; }
          96%, 100% { stroke-dashoffset: 0; opacity: 0; }
        }
        @keyframes nafLoopDropFill {
          0%, 30% { transform: translateY(58px); }
          56%, 100% { transform: translateY(0px); }
        }
        @keyframes nafLoopDropPop {
          0%, 28% { opacity: 0; transform: scale(0.86); }
          52% { opacity: 1; transform: scale(1.04); }
          60%, 86% { opacity: 1; transform: scale(1); }
          96%, 100% { opacity: 0; transform: scale(0.96); }
        }
        @keyframes nafLoopTextNew {
          0%, 42% { opacity: 0; transform: translateY(6px); }
          56%, 86% { opacity: 1; transform: translateY(0); }
          96%, 100% { opacity: 0; transform: translateY(0); }
        }
        @keyframes nafLoopTextMain {
          0%, 46% { opacity: 0; transform: translateX(-14px); }
          62%, 86% { opacity: 1; transform: translateX(0); }
          96%, 100% { opacity: 0; transform: translateX(0); }
        }
        @keyframes nafLoopPill {
          0%, 56% { opacity: 0; transform: scale(0.6) translateY(5px); }
          68% { opacity: 1; transform: scale(1.08) translateY(0); }
          74%, 86% { opacity: 1; transform: scale(1) translateY(0); }
          96%, 100% { opacity: 0; transform: scale(0.9); }
        }

        .naf-r-front { stroke-dasharray: 102; stroke-dashoffset: 102; animation: nafDrawFront 0.75s cubic-bezier(0.22, 1, 0.36, 1) 0.05s forwards; }
        .naf-r-echo  { stroke-dasharray: 102; stroke-dashoffset: 102; opacity: 0; animation: nafDrawEcho 0.7s cubic-bezier(0.22, 1, 0.36, 1) 0.32s forwards; }
        .naf-r-ribs  { stroke-dasharray: 102; stroke-dashoffset: 102; opacity: 0; animation: nafDrawRibs 0.55s ease-out 0.45s forwards; }
        .naf-r-fill  { transform: translateY(58px); animation: nafDropFill 0.65s cubic-bezier(0.22, 1, 0.36, 1) 0.55s forwards; }
        .naf-r-drop  { opacity: 0; transform-box: fill-box; transform-origin: center; animation: nafDropPop 0.65s cubic-bezier(0.22, 1, 0.36, 1) 0.52s forwards; }
        .naf-r-new   { opacity: 0; animation: nafTextSlide 0.45s ease-out 0.72s forwards; }
        .naf-r-main  { opacity: 0; animation: nafTextSlide 0.55s cubic-bezier(0.22, 1, 0.36, 1) 0.8s forwards; }
        .naf-r-pill  { opacity: 0; transform-box: fill-box; transform-origin: center; animation: nafPillPop 0.5s cubic-bezier(0.22, 1, 0.36, 1) 1.02s forwards; }

        .naf-l-front { stroke-dasharray: 102; stroke-dashoffset: 102; animation: nafLoopFront 2.4s cubic-bezier(0.22, 1, 0.36, 1) infinite; }
        .naf-l-echo  { stroke-dasharray: 102; stroke-dashoffset: 102; animation: nafLoopEcho 2.4s cubic-bezier(0.22, 1, 0.36, 1) infinite; }
        .naf-l-ribs  { stroke-dasharray: 102; stroke-dashoffset: 102; animation: nafLoopRibs 2.4s ease-out infinite; }
        .naf-l-fill  { animation: nafLoopDropFill 2.4s cubic-bezier(0.22, 1, 0.36, 1) infinite; }
        .naf-l-drop  { transform-box: fill-box; transform-origin: center; animation: nafLoopDropPop 2.4s cubic-bezier(0.22, 1, 0.36, 1) infinite; }
        .naf-l-new   { animation: nafLoopTextNew 2.4s ease-out infinite; }
        .naf-l-main  { animation: nafLoopTextMain 2.4s cubic-bezier(0.22, 1, 0.36, 1) infinite; }
        .naf-l-pill  { transform-box: fill-box; transform-origin: center; animation: nafLoopPill 2.4s cubic-bezier(0.22, 1, 0.36, 1) infinite; }

        @media (prefers-reduced-motion: reduce) {
          .naf-r-front, .naf-r-echo, .naf-r-ribs, .naf-r-fill, .naf-r-drop, .naf-r-new, .naf-r-main, .naf-r-pill,
          .naf-l-front, .naf-l-echo, .naf-l-ribs, .naf-l-fill, .naf-l-drop, .naf-l-new, .naf-l-main, .naf-l-pill {
            animation: none !important;
            stroke-dashoffset: 0 !important;
            opacity: 1 !important;
            transform: none !important;
          }
        }
      `}</style>

      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox={viewBox}
        fill="none"
        className="h-full w-auto overflow-visible"
        role="img"
        aria-label="New AssiutFlow TWIN"
      >
        <defs>
          <linearGradient id={fId} x1="14" y1="14" x2="96" y2="106" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#22D3EE" />
            <stop offset="55%" stopColor="#38BDF8" />
            <stop offset="100%" stopColor="#0284C7" />
          </linearGradient>
          <linearGradient id={eId} x1="68" y1="14" x2="112" y2="104" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#FEF08A" />
            <stop offset="50%" stopColor="#E9C98B" />
            <stop offset="100%" stopColor="#B47B2B" />
          </linearGradient>
          <linearGradient id={dId} x1="56" y1="30" x2="56" y2="86" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#F3DCA8" />
            <stop offset="55%" stopColor="#22D3EE" />
            <stop offset="100%" stopColor="#0284C7" />
          </linearGradient>
          <clipPath id={dropClipId}>
            <rect
              x="34"
              y="30"
              width="44"
              height="58"
              className={isAnim ? (isLoop ? 'naf-l-fill' : 'naf-r-fill') : undefined}
            />
          </clipPath>
          {isFull && (
            <>
              <linearGradient id={flId} x1="258" y1="45" x2="360" y2="90" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stopColor="#22D3EE" />
                <stop offset="100%" stopColor="#38BDF8" />
              </linearGradient>
              <linearGradient id={pId} x1="360" y1="34" x2="426" y2="60" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stopColor="#0EA5E9" />
                <stop offset="100%" stopColor="#D4A857" />
              </linearGradient>
            </>
          )}
        </defs>

        <g transform={isFull ? undefined : 'translate(2, 4)'}>
          {/* Back Golden Twin Echo — draws & slides out */}
          <path
            d="M71 16 L104 35 Q109 38 109 44 V76 Q109 82 104 85 L71 104"
            pathLength={100}
            stroke={`url(#${eId})`}
            strokeWidth="8.5"
            strokeLinecap="round"
            strokeLinejoin="round"
            className={isAnim ? (isLoop ? 'naf-l-echo' : 'naf-r-echo') : undefined}
          />
          {/* Front Cyan Hexagon — traces cleanly around perimeter */}
          <path
            d="M51 16 Q56 13 61 16 L91 34 Q96 37 96 43 V77 Q96 83 91 86 L61 104 Q56 107 51 104 L21 86 Q16 83 16 77 V43 Q16 37 21 34 Z"
            pathLength={100}
            stroke={`url(#${fId})`}
            strokeWidth="8.5"
            strokeLinecap="round"
            strokeLinejoin="round"
            className={isAnim ? (isLoop ? 'naf-l-front' : 'naf-r-front') : undefined}
          />
          {/* 3D Inner Cube Ribs — draw outward */}
          <path
            d="M21 40 L56 61 L91 40 M56 61 V102"
            pathLength={100}
            stroke="#38BDF8"
            strokeWidth="3.2"
            strokeLinecap="round"
            opacity="0.34"
            className={isAnim ? (isLoop ? 'naf-l-ribs' : 'naf-r-ribs') : undefined}
          />
          {/* Water Droplet — fills smoothly from bottom up */}
          <g className={isAnim ? (isLoop ? 'naf-l-drop' : 'naf-r-drop') : undefined}>
            <g clipPath={`url(#${dropClipId})`}>
              <path
                d="M56 32 C56 32, 38 53, 38 66.5 C38 76.5, 46 84.5, 56 84.5 C66 84.5, 74 76.5, 74 66.5 C74 53, 56 32, 56 32 Z"
                fill={`url(#${dId})`}
              />
              <path
                d="M46.5 65.5 C46.5 71.5, 50.5 75.5, 55.5 77"
                stroke="#060D21"
                strokeWidth="3.4"
                strokeLinecap="round"
                opacity="0.45"
              />
            </g>
          </g>
        </g>

        {isFull && (
          <>
            <text
              x="136"
              y="42"
              fill="#E9C98B"
              fontFamily="system-ui, -apple-system, 'Segoe UI', sans-serif"
              fontSize="14"
              fontWeight="700"
              letterSpacing="4.5"
              className={isAnim ? (isLoop ? 'naf-l-new' : 'naf-r-new') : undefined}
            >
              NEW
            </text>
            <text
              x="134"
              y="84"
              fontFamily="system-ui, -apple-system, 'Segoe UI', sans-serif"
              fontSize="44"
              letterSpacing="-1.2"
              className={isAnim ? (isLoop ? 'naf-l-main' : 'naf-r-main') : undefined}
            >
              <tspan fill="#F8FAFC" fontWeight="800">
                Assiut
              </tspan>
              <tspan fill={`url(#${flId})`} fontWeight="700">
                Flow
              </tspan>
            </text>
            <g className={isAnim ? (isLoop ? 'naf-l-pill' : 'naf-r-pill') : undefined}>
              <rect x="360" y="34" width="66" height="26" rx="13" fill={`url(#${pId})`} />
              <text
                x="393"
                y="51.5"
                textAnchor="middle"
                fill="#FFFFFF"
                fontFamily="system-ui, -apple-system, 'Segoe UI', sans-serif"
                fontSize="12.5"
                fontWeight="800"
                letterSpacing="1.1"
              >
                TWIN
              </text>
            </g>
          </>
        )}
      </svg>
    </span>
  );
};
