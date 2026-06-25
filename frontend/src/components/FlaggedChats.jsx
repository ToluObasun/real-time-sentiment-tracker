// frontend/src/components/FlaggedChats.jsx
// Widget displaying conversations flagged for high distress (score >= 0.75) and their Gemini aspect breakdown.

import React, { useState } from 'react';
import { AlertCircle, FileText, ChevronRight, BarChart3, Star } from 'lucide-react';

export default function FlaggedChats({ flaggedConversations = [], selectedConv, onSelectConv }) {
  
  return (
    <div id="flagged-conversations-panel" className="glass-panel rounded-2xl p-6 flex flex-col h-[520px]">
      <div className="flex items-center gap-3 mb-4 border-b border-slate-800 pb-3">
        <AlertCircle className="text-rose-500 animate-pulse" size={18} />
        <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider">
          Flagged Conversations & Aspect Details
        </h3>
      </div>

      <div className="flex-1 flex gap-4 min-h-0">
        {/* Left Side: List of Flagged Conversations */}
        <div className="w-[45%] flex flex-col space-y-2 overflow-y-auto pr-1">
          {flaggedConversations.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-slate-600 text-xs gap-1.5 text-center px-4">
              <AlertCircle size={28} className="opacity-30" />
              <span>No active flagged conversations (Score &ge; 0.75).</span>
            </div>
          ) : (
            flaggedConversations.map((conv) => {
              const isSelected = selectedConv?.conv_id === conv.conv_id;
              // Map composite score from -1.0/1.0 to percentage distress (0-100)
              const distressPct = Math.round(((conv.overall_sentiment_score * -1.0 + 1.0) / 2.0) * 100);

              return (
                <button
                  key={conv.conv_id}
                  onClick={() => onSelectConv(conv)}
                  className={`flagged-card w-full text-left p-3.5 border rounded-xl transition-all duration-200 flex items-center justify-between ${
                    isSelected 
                      ? 'bg-rose-950/20 border-rose-500/50 shadow-md shadow-rose-950/20' 
                      : 'bg-slate-900/40 border-slate-850 hover:bg-slate-900/70 hover:border-slate-800'
                  }`}
                >
                  <div className="min-w-0 pr-2">
                    <div className="flex items-center gap-2 mb-1.5">
                      <span className="text-xs font-bold text-white">ID #{conv.conv_id}</span>
                      <span className="text-[10px] text-slate-500 font-medium capitalize bg-slate-950 px-1.5 py-0.5 rounded border border-white/5">
                        {conv.channel}
                      </span>
                    </div>
                    <div className="text-[10px] text-rose-400 font-bold uppercase tracking-wider">
                      Emotion: {conv.dominant_emotion}
                    </div>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <div className="text-right">
                      <div className="text-[10px] text-slate-500 font-semibold uppercase">Distress</div>
                      <div className="text-sm font-black text-rose-500">{distressPct}%</div>
                    </div>
                    <ChevronRight size={14} className="text-slate-600" />
                  </div>
                </button>
              );
            })
          )}
        </div>

        {/* Right Side: Aspect Analysis details (loaded via Gemini API) */}
        <div id="aspect-analysis-details" className="w-[55%] border-l border-slate-800/80 pl-4 flex flex-col">
          {selectedConv ? (
            <div className="h-full flex flex-col min-h-0">
              <div className="mb-3 border-b border-slate-800 pb-2 flex-shrink-0">
                <h4 className="text-xs font-extrabold text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
                  <BarChart3 size={14} className="text-rose-400" />
                  Gemini Aspect Breakdown
                </h4>
                <p className="text-[10px] text-slate-500 mt-0.5">
                  Selected Ticket ID: <span className="text-white font-bold">#{selectedConv.conv_id}</span>
                </p>
              </div>

              {/* Loop over extracted aspects */}
              <div className="flex-1 overflow-y-auto space-y-2 pr-1 min-h-0">
                {selectedConv.aspects && selectedConv.aspects.length > 0 ? (
                  selectedConv.aspects.map((asp, index) => {
                    const isNeg = asp.aspect_sentiment.toLowerCase() === 'negative';
                    const isPos = asp.aspect_sentiment.toLowerCase() === 'positive';
                    let badgeColor = 'text-cyan-400 bg-cyan-950/40 border-cyan-500/20';
                    if (isNeg) badgeColor = 'text-rose-400 bg-rose-950/40 border-rose-500/20';
                    if (isPos) badgeColor = 'text-emerald-400 bg-emerald-950/40 border-emerald-500/20';

                    return (
                      <div key={index} className="aspect-row p-3 rounded-lg border border-slate-800/60 bg-slate-900/30 flex items-center justify-between text-xs transition-all duration-150 hover:bg-slate-900/60">
                        <div className="min-w-0 pr-2">
                          <div className="font-semibold text-slate-200 capitalize truncate">{asp.aspect_topic}</div>
                          <div className="text-[9px] text-slate-500 mt-0.5 flex items-center gap-1">
                            <Star size={8} /> Confidence: {Math.round(asp.confidence_score * 100)}%
                          </div>
                        </div>
                        <span className={`px-2 py-0.5 rounded-full border text-[9px] font-bold uppercase tracking-wider ${badgeColor}`}>
                          {asp.aspect_sentiment}
                        </span>
                      </div>
                    );
                  })
                ) : (
                  <div className="h-full flex flex-col items-center justify-center text-slate-600 text-xs gap-1.5 text-center py-10">
                    <FileText size={24} className="opacity-30" />
                    <span>Aspect data loading or unflagged.</span>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="h-full flex flex-col items-center justify-center text-slate-600 text-xs gap-2 text-center">
              <FileText size={32} className="stroke-[1.5] opacity-25 animate-pulse" />
              <span>Select a flagged conversation to view fine-grained AI Aspect Analysis.</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
