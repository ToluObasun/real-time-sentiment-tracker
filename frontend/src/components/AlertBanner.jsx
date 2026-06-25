// frontend/src/components/AlertBanner.jsx
// Panel displaying active distress alerts (negative score >= 0.75) and allowing resolution.

import React from 'react';
import { AlertOctagon, CheckCircle2, ShieldAlert, Clock } from 'lucide-react';

export default function AlertBanner({ alerts = [], onResolve }) {
  
  return (
    <div id="alert-notifications-panel" className="glass-panel rounded-2xl p-6 flex flex-col h-[280px]">
      <div className="flex items-center justify-between mb-4 border-b border-slate-800 pb-3 flex-shrink-0">
        <div className="flex items-center gap-2.5">
          <ShieldAlert className="text-rose-500" size={18} />
          <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider">
            Critical Distress Alerts
          </h3>
        </div>
        <span className="text-xs font-bold text-rose-500 bg-rose-950/40 px-2 py-0.5 border border-rose-500/20 rounded-full animate-pulse">
          {alerts.length} Active
        </span>
      </div>

      <div className="flex-1 overflow-y-auto space-y-3 pr-1">
        {alerts.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-slate-600 text-xs gap-1.5 py-6">
            <CheckCircle2 size={28} className="text-emerald-500/60" />
            <span>All systems clear. No active distress alerts.</span>
          </div>
        ) : (
          alerts.map((alert) => (
            <div 
              key={alert.alert_id}
              className="alert-card critical-alert critical-pulse border border-rose-500/50 rounded-xl p-3 bg-rose-950/10 flex items-center justify-between transition-all duration-300"
            >
              <div className="flex items-start gap-3">
                <div className="w-8 h-8 rounded-lg bg-rose-950/50 border border-rose-500/30 flex items-center justify-center text-rose-400 flex-shrink-0 mt-0.5">
                  <AlertOctagon size={16} />
                </div>
                <div>
                  <div className="font-bold text-slate-200 text-xs">
                    Distress Detected in Chat <span className="text-white font-extrabold">#{alert.conv_id}</span>
                  </div>
                  <div className="text-[10px] text-slate-400 mt-1 flex items-center gap-1.5">
                    <span className="text-rose-400 font-bold uppercase">{alert.trigger_emotion}</span>
                    <span className="text-slate-600">•</span>
                    <span>Score: <span className="font-bold text-slate-300">{Math.round(alert.trigger_score * 100)}%</span></span>
                    <span className="text-slate-600">•</span>
                    <span className="flex items-center gap-0.5"><Clock size={8} /> {new Date(alert.triggered_at).toLocaleTimeString()}</span>
                  </div>
                </div>
              </div>

              {/* Action Button */}
              <button
                onClick={() => onResolve(alert.alert_id)}
                className="resolve-btn ml-4 text-[10px] font-bold uppercase tracking-wider bg-rose-950/40 hover:bg-rose-500 text-rose-400 hover:text-white border border-rose-500/30 hover:border-transparent py-1.5 px-3 rounded-lg transition-all duration-200"
              >
                Resolve Alert
              </button>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
