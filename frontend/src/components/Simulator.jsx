// frontend/src/components/Simulator.jsx
// Collapsible control panel allowing manual injection of mock customer interactions to test the AI pipeline.

import React, { useState } from 'react';
import { Play, Wifi, WifiOff, Terminal, Sliders, ChevronDown, ChevronUp } from 'lucide-react';

export default function Simulator({ socketConnected }) {
  const [isOpen, setIsOpen] = useState(true);
  const [loading, setLoading] = useState(null);
  const [log, setLog] = useState("System ready. Click simulation buttons below.");

  // Handler to post mock messages to the backend API
  const handleSimulate = async (type, content, source) => {
    setLoading(type);
    setLog(`Injecting message: "${content.substring(0, 35)}..."`);
    
    try {
      const response = await fetch('http://localhost:8000/api/messages/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content,
          source,
          sender_type: 'customer'
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setLog(`[Success] Message queued at: ${new Date(data.timestamp).toLocaleTimeString()}`);
      } else {
        const err = await response.json();
        setLog(`[Error] Server returned status ${response.status}: ${err.detail || 'Failed'}`);
      }
    } catch (e) {
      setLog(`[Connection Error] Could not connect to backend API: ${e.message}`);
    } finally {
      setLoading(null);
    }
  };

  return (
    <div className="glass-panel rounded-2xl overflow-hidden shadow-lg border border-slate-800">
      {/* Header bar toggle */}
      <button 
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-6 py-4 flex items-center justify-between bg-slate-900/50 hover:bg-slate-900/80 transition-colors"
      >
        <div className="flex items-center gap-2 text-slate-300 font-semibold text-sm">
          <Sliders size={16} className="text-emerald-400" />
          <span>Interactive AI Pipeline Simulator</span>
        </div>
        <div className="flex items-center gap-4">
          {/* WebSocket Status Indicator */}
          <div className="flex items-center gap-1.5 text-[10px] uppercase font-bold tracking-wider">
            {socketConnected ? (
              <>
                <Wifi size={12} className="text-emerald-400" />
                <span className="text-emerald-400">WS Active</span>
              </>
            ) : (
              <>
                <WifiOff size={12} className="text-rose-400" />
                <span className="text-rose-400">WS Offline</span>
              </>
            )}
          </div>
          {isOpen ? <ChevronUp size={16} className="text-slate-500" /> : <ChevronDown size={16} className="text-slate-500" />}
        </div>
      </button>

      {/* Main Panel Content */}
      {isOpen && (
        <div className="p-6 bg-slate-950/20 border-t border-slate-900 space-y-4">
          
          {/* Output log console */}
          <div className="bg-black/40 border border-slate-900 rounded-xl p-3 font-mono text-[10px] text-emerald-400 flex items-start gap-2.5">
            <Terminal size={14} className="text-slate-500 flex-shrink-0 mt-0.5" />
            <span className="break-words select-none">{log}</span>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {/* Simulation button 1 */}
            <button
              disabled={loading !== null}
              onClick={() => handleSimulate(
                'happy',
                'Your team solved my checkout problem in just two minutes. Excellent customer service!',
                'chat'
              )}
              className="py-2.5 px-3 rounded-xl border border-emerald-500/20 hover:border-emerald-500 bg-emerald-950/10 hover:bg-emerald-950/30 text-emerald-400 text-xs font-bold transition-all duration-200 flex items-center justify-center gap-1.5 disabled:opacity-50"
            >
              <Play size={12} fill="currentColor" /> Happy Support Chat
            </button>

            {/* Simulation button 2 */}
            <button
              disabled={loading !== null}
              onClick={() => handleSimulate(
                'billing',
                'URGENT: This is ridiculous! I checked my bank statement and you charged me twice for my billing subscription! Refund my duplicate payment immediately!',
                'chat'
              )}
              className="py-2.5 px-3 rounded-xl border border-rose-500/20 hover:border-rose-500 bg-rose-950/10 hover:bg-rose-950/30 text-rose-400 text-xs font-bold transition-all duration-200 flex items-center justify-center gap-1.5 disabled:opacity-50"
            >
              <Play size={12} fill="currentColor" /> Angry Billing (Gemini T2)
            </button>

            {/* Simulation button 3 */}
            <button
              disabled={loading !== null}
              onClick={() => handleSimulate(
                'performance',
                'Your web dashboard loading speed is extremely slow today, and the app continues to lag and crash when trying to edit my settings.',
                'twitter'
              )}
              className="py-2.5 px-3 rounded-xl border border-amber-500/20 hover:border-amber-500 bg-amber-950/10 hover:bg-amber-950/30 text-amber-400 text-xs font-bold transition-all duration-200 flex items-center justify-center gap-1.5 disabled:opacity-50"
            >
              <Play size={12} fill="currentColor" /> Frustrated App (Gemini T2)
            </button>

            {/* Simulation button 4 */}
            <button
              disabled={loading !== null}
              onClick={() => handleSimulate(
                'query',
                'What is the refund policy for active subscriptions and how do I cancel my account?',
                'reddit'
              )}
              className="py-2.5 px-3 rounded-xl border border-cyan-500/20 hover:border-cyan-500 bg-cyan-950/10 hover:bg-cyan-950/30 text-cyan-400 text-xs font-bold transition-all duration-200 flex items-center justify-center gap-1.5 disabled:opacity-50"
            >
              <Play size={12} fill="currentColor" /> Neutral Query
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
