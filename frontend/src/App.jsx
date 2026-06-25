// frontend/src/App.jsx
// Main supervisor dashboard app coordinator managing WebSocket streaming and REST API bindings.

import React, { useState, useEffect } from 'react';
import { Shield, LayoutDashboard, Cpu, Database, RefreshCw } from 'lucide-react';

import BrandHealth from './components/BrandHealth';
import LiveFeed from './components/LiveFeed';
import FlaggedChats from './components/FlaggedChats';
import AgentMetrics from './components/AgentMetrics';
import AlertBanner from './components/AlertBanner';
import TrendsChart from './components/TrendsChart';
import Simulator from './components/Simulator';

export default function App() {
  const [messages, setMessages] = useState([]);
  const [activeAlerts, setActiveAlerts] = useState([]);
  const [flaggedConvs, setFlaggedConvs] = useState([]);
  const [agentsMetrics, setAgentsMetrics] = useState([]);
  const [kpis, setKpis] = useState({ active_conversations: 0, active_alerts: 0, brand_health_score: 75.0 });
  const [trendsData, setTrendsData] = useState([]);
  
  const [selectedConversation, setSelectedConversation] = useState(null);
  const [socketConnected, setSocketConnected] = useState(false);

  // REST API URL endpoints
  const API_BASE = 'http://localhost:8000/api';

  // 1. Fetch initial historical database records on page mount
  const fetchInitialData = async () => {
    try {
      // Fetch KPIs (Brand Health, active totals)
      const kpisRes = await fetch(`${API_BASE}/dashboard/kpis`);
      if (kpisRes.ok) setKpis(await kpisRes.json());

      // Fetch satisfaction trends data
      const trendsRes = await fetch(`${API_BASE}/dashboard/trends`);
      if (trendsRes.ok) setTrendsData(await trendsRes.json());

      // Fetch active alerts
      const alertsRes = await fetch(`${API_BASE}/alerts/active`);
      if (alertsRes.ok) setActiveAlerts(await alertsRes.json());

      // Fetch active agents and metrics
      const agentsRes = await fetch(`${API_BASE}/agents/`);
      if (agentsRes.ok) {
        const agentsList = await agentsRes.json();
        // Fetch workload metrics for each agent profile
        const enrichedAgents = await Promise.all(
          agentsList.map(async (agent) => {
            const metricsRes = await fetch(`${API_BASE}/agents/${agent.agent_id}/metrics`);
            if (metricsRes.ok) {
              const data = await metricsRes.json();
              return { ...agent, metrics: data.metrics };
            }
            return agent;
          })
        );
        setAgentsMetrics(enrichedAgents);
      }

      // Fetch conversations to populate flagged lists
      const convsRes = await fetch(`${API_BASE}/conversations/`);
      if (convsRes.ok) {
        const convs = await convsRes.json();
        // Filter conversations that cross the distress score threshold (Score >= 0.75 in negative scale)
        // Since database overall_sentiment_score maps Positive (1.0) to Negative (-1.0),
        // we check if overall_sentiment_score <= -0.5 (representing high negative density)
        const flagged = convs.filter(c => c.overall_sentiment_score <= -0.5);
        
        // Fetch detailed aspect breakdowns for flagged chats
        const enrichedFlagged = await Promise.all(
          flagged.map(async (c) => {
            const detailsRes = await fetch(`${API_BASE}/conversations/${c.conv_id}`);
            if (detailsRes.ok) {
              const details = await detailsRes.json();
              // Extract all aspects from the message transcript history
              const allAspects = [];
              details.messages.forEach(m => {
                if (m.aspects) allAspects.push(...m.aspects);
              });
              return { ...c, aspects: allAspects };
            }
            return c;
          })
        );
        setFlaggedConvs(enrichedFlagged);
      }

    } catch (e) {
      console.error("API Initial Load error: Could not fetch dashboard metrics.", e);
    }
  };

  // 2. Resolve an active alert manually
  const handleResolveAlert = async (alertId) => {
    try {
      const response = await fetch(`${API_BASE}/alerts/${alertId}/resolve`, {
        method: 'PUT'
      });
      if (response.ok) {
        // Remove from local UI list
        setActiveAlerts(prev => prev.filter(a => a.alert_id !== alertId));
        // Refresh dashboard totals
        fetchInitialData();
      }
    } catch (e) {
      console.error("Error resolving alert:", e);
    }
  };

  // 3. Connect WebSockets and setup state listeners
  useEffect(() => {
    fetchInitialData();

    // Establish WebSocket pipeline connection to FastAPI
    const socket = new WebSocket('ws://localhost:8000/ws/dashboard');

    socket.onopen = () => {
      setSocketConnected(true);
      console.log("WebSocket stream connected successfully.");
    };

    socket.onclose = () => {
      setSocketConnected(false);
      console.log("WebSocket stream disconnected. Re-trying...");
    };

    // Handler when a real-time message is pushed from Redis -> FastAPI -> Browser
    socket.onmessage = (event) => {
      const updateData = JSON.parse(event.data);
      handleIncomingUpdate(updateData);
    };

    return () => {
      socket.close();
    };
  }, []);

  // Process incoming updates (both from WebSocket and Playwright E2E Mock triggers)
  const handleIncomingUpdate = (updateData) => {
    console.log("Ingested real-time pipeline update:", updateData);

    // 1. Append message details to feed
    if (updateData.content) {
      setMessages(prev => [updateData, ...prev]);
    }

    // 2. If an Alert was triggered, add to top of warning panel
    if (updateData.alert) {
      setActiveAlerts(prev => [updateData.alert, ...prev]);
    }

    // 3. If aspects were extracted, update or append flagged conversation list
    if (updateData.aspects && updateData.aspects.length > 0) {
      const newFlaggedConv = {
        conv_id: updateData.conv_id,
        channel: updateData.source,
        overall_sentiment_score: updateData.conversation?.overall_sentiment_score || -0.75,
        dominant_emotion: updateData.sentiment?.dominant_emotion || "Anger",
        aspects: updateData.aspects
      };

      setFlaggedConvs(prev => {
        const filtered = prev.filter(c => c.conv_id !== newFlaggedConv.conv_id);
        return [newFlaggedConv, ...filtered];
      });

      // Automatically focus aspect viewer on the newly flagged distressed conversation
      setSelectedConversation(newFlaggedConv);
    }

    // 4. If we receive a social mention, update brand health score
    if (updateData.source === 'reddit' || updateData.source === 'twitter') {
      fetchInitialData();
    }

    // Fallback: trigger a refresh of stats to keep values synchronized
    fetchInitialData();
  };

  // Expose hooks to window context to allow automated Playwright E2E tests to trigger mock sockets
  useEffect(() => {
    window.mockSendWebSocketMessage = (data) => {
      handleIncomingUpdate(data);
    };
  }, [messages, activeAlerts, flaggedConvs]);

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col font-sans">
      
      {/* Premium Dashboard Header Bar */}
      <header className="border-b border-slate-900 bg-slate-950/80 backdrop-blur-md sticky top-0 z-50 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-rose-500 to-amber-500 flex items-center justify-center text-white shadow-lg shadow-rose-950/30">
            <Shield size={20} />
          </div>
          <div>
            <h1 className="text-base font-extrabold text-white tracking-tight flex items-center gap-2">
              Sentiment Monitoring System
            </h1>
            <p className="text-[10px] text-slate-500 font-semibold uppercase tracking-wider">
              Miva Open University Project • Supervisor Panel
            </p>
          </div>
        </div>

        {/* Global Connection Badges */}
        <div className="flex items-center gap-4 text-xs font-semibold text-slate-400">
          <div className="flex items-center gap-1.5 border border-slate-900 bg-slate-900/30 px-3 py-1.5 rounded-lg">
            <Database size={13} className="text-emerald-500" />
            <span>PostgreSQL: <span className="text-slate-200">Online (5433)</span></span>
          </div>
          <div className="flex items-center gap-1.5 border border-slate-900 bg-slate-900/30 px-3 py-1.5 rounded-lg">
            <Cpu size={13} className="text-emerald-500" />
            <span>AI Pipeline: <span className="text-slate-200">2-Tier Active</span></span>
          </div>
          <button 
            onClick={fetchInitialData} 
            className="p-1.5 border border-slate-900 bg-slate-900/30 hover:bg-slate-900 rounded-lg text-slate-400 hover:text-white transition-colors"
            title="Refresh Database Stats"
          >
            <RefreshCw size={13} />
          </button>
        </div>
      </header>

      {/* Main Grid Layout Container */}
      <main className="flex-1 p-6 space-y-6 max-w-7xl mx-auto w-full">
        
        {/* Row 1: Interactive AI pipeline control console */}
        <Simulator socketConnected={socketConnected} />

        {/* Row 2: Stats cards and primary gauge indicator */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* KPI Widget 1: Active Support Chats */}
          <div className="glass-panel rounded-2xl p-6 relative overflow-hidden shadow-lg">
            <div className="text-slate-500 font-semibold uppercase tracking-wider text-xs">Active Conversations</div>
            <div className="text-4xl font-extrabold text-white mt-2">{kpis.active_conversations}</div>
            <div className="text-[10px] text-slate-500 mt-2 font-medium">Chats currently open with customers</div>
          </div>

          {/* KPI Widget 2: Distress Alerts */}
          <div className={`glass-panel rounded-2xl p-6 relative overflow-hidden shadow-lg border transition-all duration-300 ${
            kpis.active_alerts > 0 ? 'border-rose-500/20 shadow-rose-950/5' : ''
          }`}>
            <div className="text-slate-500 font-semibold uppercase tracking-wider text-xs">Unresolved Distress Alerts</div>
            <div className={`text-4xl font-extrabold mt-2 ${kpis.active_alerts > 0 ? 'text-rose-500' : 'text-white'}`}>
              {kpis.active_alerts}
            </div>
            <div className="text-[10px] text-slate-500 mt-2 font-medium">Upset clients requiring supervisor care</div>
          </div>

          {/* KPI Widget 3: Radial Brand Health Index */}
          <BrandHealth score={kpis.brand_health_score} />
        </div>

        {/* Row 3: Live chat streams and Aspect details */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <LiveFeed messages={messages} />
          
          <FlaggedChats 
            flaggedConversations={flaggedConvs}
            selectedConv={selectedConversation}
            onSelectConv={setSelectedConversation}
          />
        </div>

        {/* Row 4: Leaderboards, active alert grids, and charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1">
            <AgentMetrics agentsMetrics={agentsMetrics} />
          </div>
          <div className="lg:col-span-1">
            <AlertBanner 
              alerts={activeAlerts} 
              onResolve={handleResolveAlert} 
            />
          </div>
          <div className="lg:col-span-1">
            <TrendsChart chartData={trendsData} />
          </div>
        </div>
      </main>
    </div>
  );
}
