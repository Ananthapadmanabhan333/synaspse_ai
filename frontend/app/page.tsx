"use client";

import { useEffect, useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AreaChart, Area, XAxis, YAxis, Tooltip as RechartsTooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import { Activity, AlertTriangle, CheckCircle, Play, RefreshCw, Zap, TrendingUp, DollarSign, Database, ShieldAlert, FileText, X, Settings2, Cpu, Network, Shield } from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

type DashboardData = {
  anomalies_detected: any[];
  decisions: any[];
  audit_trail: any[];
  financial_impact: number;
  revenue_recovered: number;
  efficiency: string;
};

export default function EnterpriseDashboard() {
  const [liveLog, setLiveLog] = useState<any[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [apiKey, setApiKey] = useState("");
  const [agentToggles, setAgentToggles] = useState({
    intelligence: true,
    risk: true,
    decision: true,
    action: true,
    healing: true
  });

  const [dashboard, setDashboard] = useState<DashboardData>({
    anomalies_detected: [],
    decisions: [],
    audit_trail: [],
    financial_impact: 0,
    revenue_recovered: 0,
    efficiency: "Optimized"
  });
  
  const [chartData, setChartData] = useState<any[]>(
    [
      { name: "Week 1", cost: 45000, optimized: 40000 },
      { name: "Week 2", cost: 50000, optimized: 41000 },
      { name: "Week 3", cost: 120000, optimized: 50000 },
      { name: "Week 4", cost: 80000, optimized: 40000 },
    ]
  );

  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight;
    }
  }, [liveLog]);

  const startStream = () => {
    setLiveLog([]);
    const eventSource = new EventSource(`${API_BASE}/stream`);
    
    eventSource.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setLiveLog(prev => [...prev, data]);
      
      if (data.status === "COMPLETED" || data.status === "FAILED" || data.step === "ERROR") {
        eventSource.close();
        setIsRunning(false);
      }
    };
    
    eventSource.onerror = () => {
      eventSource.close();
      setIsRunning(false);
    };
  };

  const runFullCycle = async () => {
    setIsRunning(true);
    startStream();
    try {
      const res = await fetch(`${API_BASE}/orchestrate`, { method: "POST", headers: { "X-API-KEY": apiKey } });
      const data = await res.json();
      if (data.status === "COMPLETED") {
        setDashboard({
          anomalies_detected: data.issues_detected || [],
          decisions: data.decisions_made || [],
          audit_trail: data.audit_trail || [],
          financial_impact: data.financial_impact || 0,
          revenue_recovered: data.revenue_recovered || 0,
          efficiency: data.efficiency_improvement || "Maximized"
        });

        // dynamic update to chart to show drop in costs
        setChartData((prev) => [
          ...prev,
          { name: "Now (Auto)", cost: 150000, optimized: 150000 - (data.financial_impact || 20000) }
        ]);
      }
    } catch (e) {
      console.error(e);
      setIsRunning(false);
    }
  };

  const toggleAgent = (agent: keyof typeof agentToggles) => {
    setAgentToggles(prev => ({ ...prev, [agent]: !prev[agent] }));
  };

  return (
    <div className="flex flex-col min-h-screen p-8 bg-[#02050f] text-slate-200 selection:bg-blue-600 font-sans relative overflow-x-hidden">
      {/* Abstract Background Glow */}
      <div className="absolute top-[-200px] left-1/2 -translate-x-1/2 w-[800px] h-[500px] bg-blue-900/10 blur-[150px] rounded-full pointer-events-none" />

      {/* Control Panel Modal Overlay Removed */}

      {/* Header */}
      <header className="flex flex-col md:flex-row items-start md:items-center justify-between mb-8 pb-6 border-b border-slate-800 z-10 relative">
        <div className="flex items-center gap-4">
          <div className="p-3 bg-blue-600/10 border border-blue-500/30 rounded-xl glow shadow-blue-500/20 shadow-lg relative overflow-hidden">
            <Zap className="text-blue-400 w-8 h-8" />
            <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 4, ease: "linear" }} className="absolute inset-0 bg-gradient-to-tr from-transparent via-blue-400/10 to-transparent" />
          </div>
          <div>
            <h1 className="text-3xl font-extrabold tracking-tight text-white bg-clip-text">
              Synapse AI
            </h1>
            <p className="text-sm font-medium text-slate-400 tracking-wide uppercase mt-1">Autonomous Enterprise Decision Engine</p>
          </div>
        </div>

        <div className="flex gap-4 mt-4 md:mt-0">
          <button 
             onClick={runFullCycle}
             disabled={isRunning}
             className="flex items-center gap-2 px-8 py-3 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 transition-all rounded-xl text-sm font-bold text-white shadow-lg glow"
          >
             {isRunning ? <RefreshCw className="w-5 h-5 animate-spin" /> : <Play className="w-5 h-5 fill-current" />}
             {isRunning ? "Orchestrating Agents..." : "Run Autonomous Cycle"}
          </button>
        </div>
      </header>

      {/* Top Metrics Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8 z-10 relative">
        {[
          { title: "Total Cost Saved", val: `₹${dashboard.financial_impact.toLocaleString()}`, icon: DollarSign, color: "text-emerald-400", bg: "bg-emerald-400/10", border: "border-emerald-500/20" },
          { title: "Revenue Recovered", val: `₹${dashboard.revenue_recovered.toLocaleString()}`, icon: TrendingUp, color: "text-blue-400", bg: "bg-blue-400/10", border: "border-blue-500/20" },
          { title: "Risks Detected", val: dashboard.anomalies_detected.length, icon: ShieldAlert, color: "text-rose-400", bg: "bg-rose-400/10", border: "border-rose-500/20" },
          { title: "Actions Executed", val: dashboard.decisions.length, icon: CheckCircle, color: "text-indigo-400", bg: "bg-indigo-400/10", border: "border-indigo-500/20" },
        ].map((m, i) => (
          <motion.div 
            initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.1 }}
            key={i} className={`p-6 rounded-2xl bg-slate-900/50 border ${m.border} backdrop-blur-md flex flex-col`}
          >
            <div className="flex justify-between items-start mb-4">
              <span className="text-sm font-semibold text-slate-400 uppercase tracking-wider">{m.title}</span>
              <div className={`p-2 rounded-lg ${m.bg}`}>
                <m.icon className={`w-5 h-5 ${m.color}`} />
              </div>
            </div>
            <motion.span 
              key={m.val}
              initial={{ scale: 1.1 }} animate={{ scale: 1 }}
              className={`text-3xl font-black ${m.color === 'text-emerald-400' ? 'text-emerald-400' : 'text-white'}`}>
              {m.val}
            </motion.span>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 flex-1 z-10 relative">
        
        {/* Live AI Decision Feed */}
        <div className="col-span-1 border border-slate-800 bg-slate-900/40 backdrop-blur-md rounded-2xl flex flex-col overflow-hidden shadow-2xl shadow-black/50">
          <div className="px-5 py-4 border-b border-slate-800 flex justify-between items-center bg-slate-900">
            <h3 className="font-bold flex items-center gap-2"><Activity className="w-4 h-4 text-blue-400 animate-pulse"/> Live AI Feed</h3>
            <span className="text-xs uppercase tracking-widest font-bold text-blue-500 px-2 py-1 bg-blue-500/10 rounded">Streaming</span>
          </div>
          <div ref={listRef} className="flex-1 overflow-y-auto p-5 space-y-4 max-h-[500px] min-h-[400px]">
            <AnimatePresence>
              {liveLog.length === 0 && <p className="text-slate-500 pt-10 text-center text-sm font-medium">System Idle. Awaiting execution...</p>}
              {liveLog.map((log, i) => (
                <motion.div 
                   key={i} 
                   initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }}
                   className="p-4 rounded-xl border border-slate-800 bg-slate-800/30 backdrop-blur"
                >
                  <div className="flex gap-2 items-center mb-2">
                    {log.status === "WARN" || log.step === "ANOMALY" ? <AlertTriangle className="w-4 h-4 text-amber-500" /> : <Activity className="w-4 h-4 text-blue-400" />}
                    <span className={`text-xs font-bold tracking-wider uppercase ${log.step === 'ANOMALY' ? 'text-amber-500' : 'text-blue-400'}`}>{log.step}</span>
                  </div>
                  <p className="text-sm text-slate-300 leading-relaxed font-mono">{log.details || log.data}</p>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        </div>

        <div className="col-span-1 lg:col-span-2 flex flex-col gap-6">
          {/* Chart Section */}
          <div className="border border-slate-800 bg-slate-900/40 backdrop-blur-md rounded-2xl p-6 h-64 flex flex-col shadow-2xl">
            <h3 className="font-bold mb-4 flex items-center gap-2"><TrendingUp className="w-4 h-4 text-emerald-400"/> Cost Impact Visualization</h3>
            <div className="flex-1 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorCost" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                    </linearGradient>
                    <linearGradient id="colorOpt" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                  <XAxis dataKey="name" stroke="#64748b" tick={{fill: '#64748b', fontSize: 12}} tickLine={false} axisLine={false} />
                  <YAxis stroke="#64748b" tick={{fill: '#64748b', fontSize: 12}} tickLine={false} axisLine={false} tickFormatter={(value) => `₹${value/1000}k`} />
                  <RechartsTooltip contentStyle={{backgroundColor: '#0f172a', border: '1px solid #1e293b', borderRadius: '8px'}} itemStyle={{color: '#f8fafc'}}/>
                  <Area type="monotone" dataKey="cost" name="Original Cost" stroke="#ef4444" strokeWidth={2} fillOpacity={1} fill="url(#colorCost)" />
                  <Area type="monotone" dataKey="optimized" name="AI Optimized Cost" stroke="#10b981" strokeWidth={2} fillOpacity={1} fill="url(#colorOpt)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Explainability Panel */}
          <div className="border border-slate-800 bg-slate-900/40 backdrop-blur-md rounded-2xl p-6 flex-1 shadow-2xl overflow-y-auto max-h-[300px]">
             <h3 className="font-bold flex items-center gap-2 mb-4"><Database className="w-4 h-4 text-indigo-400"/> AI Explainability Panel</h3>
             {dashboard.decisions.length === 0 ? (
               <div className="h-full flex items-center justify-center text-slate-600 font-medium text-sm border-2 border-dashed border-slate-800 rounded-xl">
                 No automated decisions recorded yet. Run cycle to generate insights.
               </div>
             ) : (
               <div className="space-y-4">
                 {dashboard.decisions.map((d, i) => (
                   <div key={i} className="p-4 bg-slate-800/30 rounded-xl border border-slate-700/50">
                     <div className="flex justify-between items-center mb-2">
                       <span className="font-bold text-indigo-400 flex items-center gap-2"><Zap className="w-3 h-3"/> {d.action_type || 'Action'}</span>
                       <span className="text-xs font-mono bg-emerald-500/10 text-emerald-400 px-2 py-1 rounded">Target: {d.target}</span>
                     </div>
                     <p className="text-sm text-slate-300 mb-3">{d.reasoning}</p>
                     {d.financial_impact > 0 && (
                       <div className="text-xs font-bold text-emerald-400">Estimated Impact: ₹{d.financial_impact.toLocaleString()}</div>
                     )}
                   </div>
                 ))}
               </div>
             )}
          </div>
        </div>

      </div>
    </div>
  );
}
