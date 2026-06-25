// frontend/src/components/TrendsChart.jsx
// Time-series Area Chart displaying the customer satisfaction trend over the last 24 hours.

import React from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { CalendarRange, Sparkles } from 'lucide-react';

export default function TrendsChart({ chartData = [] }) {
  
  // Custom tooltip renderer for hover details
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      return (
        <div className="glass-panel p-3 rounded-lg border border-slate-700/60 shadow-lg text-xs">
          <p className="text-slate-400 font-medium">Time: <span className="text-white font-bold">{payload[0].payload.time}</span></p>
          <p className="text-emerald-400 font-bold mt-1">Satisfaction: {payload[0].payload.satisfaction_percentage}%</p>
          <p className="text-slate-500 mt-0.5">Avg Sentiment: {payload[0].payload.sentiment_score}</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div id="trend-analytics-chart" className="glass-panel rounded-2xl p-6 flex flex-col h-[280px] relative">
      <div className="flex items-center justify-between mb-4 border-b border-slate-800 pb-3 flex-shrink-0">
        <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
          <CalendarRange size={16} className="text-emerald-400" />
          Satisfaction Trend Analytics
        </h3>
        <span className="text-[10px] text-slate-500 font-semibold uppercase flex items-center gap-0.5">
          <Sparkles size={8} /> 24 Hours
        </span>
      </div>

      <div className="flex-1 w-full min-h-0 text-[10px] text-slate-500">
        {chartData.length === 0 ? (
          <div className="h-full flex items-center justify-center text-slate-600">
            No data loaded for the last 24 hours.
          </div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart
              data={chartData}
              margin={{ top: 5, right: 10, left: -20, bottom: 0 }}
            >
              {/* Gradients definitions for Area fill */}
              <defs>
                <linearGradient id="colorSentiment" cx="0" cy="0" r="1">
                  <stop offset="5%" stopColor="#10b981" stopOpacity={0.4}/>
                  <stop offset="95%" stopColor="#10b981" stopOpacity={0.0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(51, 65, 85, 0.15)" />
              <XAxis 
                dataKey="time" 
                stroke="#64748b" 
                tickLine={false}
                axisLine={false} 
              />
              <YAxis 
                stroke="#64748b" 
                domain={[0, 100]}
                tickLine={false}
                axisLine={false}
              />
              <Tooltip content={<CustomTooltip />} />
              <Area 
                type="monotone" 
                dataKey="satisfaction_percentage" 
                stroke="#10b981" 
                strokeWidth={2}
                fillOpacity={1} 
                fill="url(#colorSentiment)" 
              />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}
