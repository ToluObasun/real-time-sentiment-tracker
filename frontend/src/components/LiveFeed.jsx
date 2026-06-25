// frontend/src/components/LiveFeed.jsx
// Scrollable feed widget displaying incoming customer messages and their sentiment scores in real-time.

import React from 'react';
import { MessageSquare, Mail, Hash, Radio, Clock, Cpu } from 'lucide-react';

export default function LiveFeed({ messages = [] }) {
  
  // Helper to resolve channel icon
  const getChannelIcon = (source) => {
    switch (source.toLowerCase()) {
      case 'twitter':
      case 'x':
        return <Hash size={14} className="text-sky-400" />;
      case 'reddit':
        return <Radio size={14} className="text-orange-400" />;
      case 'email':
      case 'helpdesk':
        return <Mail size={14} className="text-cyan-400" />;
      default:
        return <MessageSquare size={14} className="text-emerald-400" />;
    }
  };

  // Helper to resolve sentiment color classes
  const getSentimentStyles = (sentiment) => {
    if (!sentiment) return 'text-slate-400 bg-slate-900 border-slate-800';
    
    switch (sentiment.primary_sentiment.toLowerCase()) {
      case 'positive':
        return 'text-emerald-400 bg-emerald-950/40 border-emerald-500/20';
      case 'negative':
        return 'text-rose-400 bg-rose-950/40 border-rose-500/20';
      default:
        return 'text-cyan-400 bg-cyan-950/40 border-cyan-500/20';
    }
  };

  return (
    <div id="live-sentiment-feed" className="glass-panel rounded-2xl p-6 flex flex-col h-[520px]">
      <div className="flex items-center justify-between mb-4 border-b border-slate-800 pb-3">
        <div className="flex items-center gap-3">
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 ping-indicator"></div>
          <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider">
            Live Customer Sentiment Feed
          </h3>
        </div>
        <span className="text-xs text-slate-500 flex items-center gap-1">
          <Cpu size={12} /> Tier 1 Active
        </span>
      </div>

      <div 
        id="live-sentiment-feed-list" 
        className="flex-1 overflow-y-auto space-y-3 pr-1"
      >
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-slate-600 text-sm gap-2">
            <MessageSquare size={32} className="stroke-[1.5] opacity-40 animate-pulse" />
            <span>Listening for support tickets...</span>
          </div>
        ) : (
          messages.map((msg, index) => {
            const hasSentiment = !!msg.sentiment;
            const sentimentLabel = hasSentiment ? msg.sentiment.primary_sentiment : 'Agent Response';
            const emotionLabel = hasSentiment ? msg.sentiment.dominant_emotion : null;
            const isAgent = (msg.sender_type || "").toLowerCase() === 'agent';

            return (
              <div 
                key={msg.message_id || index}
                className={`message-card border rounded-xl p-4 transition-all duration-300 ${
                  isAgent 
                    ? 'bg-slate-900/25 border-slate-800/80 ml-6' 
                    : 'bg-slate-900/60 border-slate-800 hover:border-slate-700'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className={`text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded ${
                      isAgent ? 'bg-slate-800 text-slate-400' : 'bg-slate-900 text-slate-300'
                    }`}>
                      {msg.sender_type}
                    </span>
                    <span className="text-slate-600">•</span>
                    <span className="text-xs text-slate-500 flex items-center gap-1 font-medium capitalize">
                      {getChannelIcon(msg.source)} {msg.source}
                    </span>
                  </div>

                  {/* Sentiment and Emotion Badges */}
                  {!isAgent && hasSentiment && (
                    <div className="flex items-center gap-1.5">
                      <span className={`sentiment-badge text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 border rounded-full ${getSentimentStyles(msg.sentiment)}`}>
                        {sentimentLabel}
                      </span>
                      {emotionLabel && (
                        <span className="emotion-badge text-[10px] font-semibold text-slate-300 bg-slate-800 border border-slate-700/80 px-2 py-0.5 rounded-full">
                          {emotionLabel}
                        </span>
                      )}
                    </div>
                  )}
                </div>

                <p className="message-content text-sm text-slate-200 leading-relaxed font-medium break-words">
                  {msg.content}
                </p>

                {/* Footer detailing processing metadata */}
                {!isAgent && hasSentiment && (
                  <div className="flex items-center gap-3 mt-3 pt-2.5 border-t border-slate-800/50 text-[10px] text-slate-500">
                    <span className="flex items-center gap-1">
                      <Cpu size={10} /> Latency: {msg.sentiment.processing_latency_ms}ms
                    </span>
                    <span className="text-slate-800">|</span>
                    <span className="flex items-center gap-1">
                      <Clock size={10} /> {new Date(msg.sent_at).toLocaleTimeString()}
                    </span>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
