// frontend/src/components/BrandHealth.jsx
// Widget displaying the composite brand health score using an SVG radial dial.

import React from 'react';
import { Heart, Activity, TrendingUp } from 'lucide-react';

export default function BrandHealth({ score = 75 }) {
  // Determine color theme based on score value
  let strokeColor = 'stroke-emerald-500';
  let textColor = 'text-emerald-400';
  let glowColor = 'shadow-emerald-500/20';
  let statusText = 'Excellent';

  if (score < 50) {
    strokeColor = 'stroke-rose-500';
    textColor = 'text-rose-400';
    glowColor = 'shadow-rose-500/20';
    statusText = 'Critical';
  } else if (score < 75) {
    strokeColor = 'stroke-cyan-500';
    textColor = 'text-cyan-400';
    glowColor = 'shadow-cyan-500/20';
    statusText = 'Stable';
  }

  // Calculate SVG circle properties for radial gauge
  const radius = 50;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (score / 100) * circumference;

  return (
    <div id="brand-health-score" className={`glass-panel rounded-2xl p-6 relative overflow-hidden transition-all duration-300 shadow-lg ${glowColor}`}>
      {/* Decorative background glow */}
      <div className="absolute -right-10 -bottom-10 w-32 h-32 bg-slate-800 rounded-full blur-3xl opacity-30"></div>

      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
          <Heart size={16} className={textColor} />
          Brand Health Index
        </h3>
        <span className={`text-xs px-2.5 py-0.5 rounded-full font-medium border border-white/5 bg-slate-900/60 ${textColor}`}>
          {statusText}
        </span>
      </div>

      <div className="flex flex-col items-center justify-center py-4 relative">
        {/* SVG Radial Gauge */}
        <div className="relative w-36 h-36 flex items-center justify-center">
          <svg className="w-full h-full transform -rotate-90">
            {/* Background Track Circle */}
            <circle
              cx="72"
              cy="72"
              r={radius}
              className="stroke-slate-800 fill-none"
              strokeWidth="10"
            />
            {/* Glowing Active Ring */}
            <circle
              cx="72"
              cy="72"
              r={radius}
              className={`fill-none transition-all duration-500 ease-out ${strokeColor}`}
              strokeWidth="10"
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              strokeLinecap="round"
            />
          </svg>
          {/* Inner Text Display */}
          <div className="absolute text-center">
            <span id="brand-health-score-value" className="text-3xl font-extrabold tracking-tight text-white">
              {score}%
            </span>
            <div className="text-[10px] text-slate-500 font-medium uppercase tracking-wider flex items-center justify-center gap-1 mt-0.5">
              <Activity size={10} /> Live Stats
            </div>
          </div>
        </div>
      </div>

      {/* Underline Subtext Indicators */}
      <div className="grid grid-cols-2 gap-3 mt-4 pt-4 border-t border-slate-800/60 text-xs">
        <div className="flex flex-col">
          <span className="text-slate-500">Twitter/X Sentiment</span>
          <span className="font-semibold text-slate-300 mt-0.5 flex items-center gap-1">
            <TrendingUp size={12} className="text-emerald-500" /> Positive
          </span>
        </div>
        <div className="flex flex-col border-l border-slate-800/60 pl-3">
          <span className="text-slate-500">Reddit Sentiment</span>
          <span className="font-semibold text-slate-300 mt-0.5 flex items-center gap-1">
            <TrendingUp size={12} className="text-emerald-500" /> Favorable
          </span>
        </div>
      </div>
    </div>
  );
}
