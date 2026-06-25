// frontend/src/components/AgentMetrics.jsx
// Widget listing agents and displaying their workloads and average customer satisfaction scores.

import React from 'react';
import { Shield, User, ThumbsUp, Layers } from 'lucide-react';

export default function AgentMetrics({ agentsMetrics = [] }) {
  
  // Helper to determine text color for satisfaction score
  const getSatisfactionColorClass = (score) => {
    if (score >= 75) return 'text-emerald-400';
    if (score >= 60) return 'text-cyan-400';
    return 'text-amber-400';
  };

  return (
    <div id="agent-performance-metrics" className="glass-panel rounded-2xl p-6 flex flex-col h-[280px]">
      <div className="flex items-center justify-between mb-4 border-b border-slate-800 pb-3 flex-shrink-0">
        <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
          <Shield size={16} className="text-cyan-400" />
          Agent Performance Metrics
        </h3>
        <span className="text-[10px] text-slate-500 font-semibold uppercase">Real-Time</span>
      </div>

      <div className="flex-1 overflow-y-auto space-y-3 pr-1">
        {agentsMetrics.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-slate-600 text-xs gap-1.5 py-6">
            <User size={24} className="opacity-30" />
            <span>No agents configured.</span>
          </div>
        ) : (
          agentsMetrics.map((agent) => {
            const metrics = agent.metrics || {
              total_conversations: 0,
              active_conversations: 0,
              resolved_conversations: 0,
              average_satisfaction_score: 0.0
            };
            
            // Map average sentiment score (-1.0 to 1.0) into a percentage (0 to 100)
            const satisfactionPct = Math.round(((metrics.average_satisfaction_score + 1.0) / 2.0) * 100);

            return (
              <div 
                key={agent.agent_id}
                className="p-3 border border-slate-850 rounded-xl bg-slate-900/30 flex items-center justify-between text-xs transition-all duration-200 hover:border-slate-800"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-slate-800 flex items-center justify-center text-slate-400 border border-white/5 font-bold">
                    {agent.full_name.split(' ').map(n => n[0]).join('')}
                  </div>
                  <div>
                    <div className="font-bold text-slate-200">{agent.full_name}</div>
                    <div className="text-[9px] text-slate-500 mt-0.5">{agent.team}</div>
                  </div>
                </div>

                <div className="flex items-center gap-6">
                  {/* Load Metrics */}
                  <div className="text-center">
                    <span className="text-[9px] text-slate-500 font-semibold uppercase flex items-center gap-0.5 justify-center">
                      <Layers size={8} /> Chats
                    </span>
                    <span className="font-bold text-slate-300 block mt-0.5">
                      {metrics.total_conversations} <span className="text-[10px] text-slate-500 font-normal">({metrics.active_conversations} active)</span>
                    </span>
                  </div>

                  {/* Customer Rating score */}
                  <div className="text-center border-l border-slate-800/80 pl-4 min-w-[70px]">
                    <span className="text-[9px] text-slate-500 font-semibold uppercase flex items-center gap-0.5 justify-center">
                      <ThumbsUp size={8} /> Satisfaction
                    </span>
                    <span className={`font-extrabold block mt-0.5 ${getSatisfactionColorClass(satisfactionPct)}`}>
                      {satisfactionPct}%
                    </span>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
