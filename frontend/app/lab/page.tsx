"use client";

import { useState } from 'react';
import { ShieldAlert, RefreshCw, Activity, Terminal } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const API_BASE = 'http://localhost:8000/api';

export default function SimulationLab() {
  const [logs, setLogs] = useState<{step?: string; status?: string; details?: string; data?: string}[]>([]);
  const [loading, setLoading] = useState(false);
  const [fixing, setFixing] = useState(false);

  const simulateFailure = async () => {
    setLoading(true);
    try {
      await fetch(`${API_BASE}/simulate-failure`, { method: "POST" });
      setLogs([{ step: "SIMULATION", status: "WARN", details: "Critical Database Overflow Simulated! Require Self-Healing." }]);
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  };

  const autoFix = async () => {
    setFixing(true);
    
    const eventSource = new EventSource(`${API_BASE}/stream`);
    eventSource.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setLogs(prev => [...prev, data]);
      
      if (data.status === "COMPLETED" || data.status === "FAILED" || data.step === "ERROR") {
        eventSource.close();
        setFixing(false);
      }
    };
    
    eventSource.onerror = () => {
      eventSource.close();
      setFixing(false);
    };

    try {
      await fetch(`${API_BASE}/orchestrate`, { method: "POST" });
    } catch (e) {
      console.error(e);
      setFixing(false);
    }
  };

  return (
    <div className="p-10 font-sans max-w-6xl mx-auto h-screen flex flex-col">
      <header className="mb-6">
        <h1 className="text-3xl font-extrabold text-white tracking-tight flex items-center gap-3">
          <Terminal className="w-8 h-8 text-amber-500" /> Simulation Lab
        </h1>
        <p className="text-slate-400 mt-2">Inject catastrophic enterprise failures and watch Synapse isolate & eradicate them instantly.</p>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 flex-1">
        
        {/* Disaster Injection UI */}
        <div className="bg-slate-900/40 border border-slate-800 rounded-2xl p-6 relative overflow-hidden flex flex-col">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-amber-500 to-rose-600" />
          
          <h2 className="text-xl font-bold text-white mb-6">Disaster Scenarios</h2>
          <div className="space-y-4">
            <div className="p-4 rounded-xl border border-rose-500/20 bg-rose-500/10 hover:bg-rose-500/20 transition-all group flex items-start gap-4 cursor-pointer" onClick={simulateFailure}>
              <div className="p-3 bg-rose-600/20 rounded-lg"><ShieldAlert className="w-6 h-6 text-rose-500" /></div>
              <div>
                <h3 className="text-rose-400 font-bold mb-1 group-hover:text-rose-300">Catastrophic Cost Spike & Vendor Outage</h3>
                <p className="text-xs text-rose-500/70">Injects a $250k compute overflow while disabling your primary vendor.</p>
              </div>
            </div>
            
            <div className="p-4 rounded-xl border border-slate-700/50 bg-slate-800/30 opacity-50 flex items-start gap-4">
              <div className="p-3 bg-slate-700/50 rounded-lg"><Activity className="w-6 h-6 text-slate-500" /></div>
              <div>
                <h3 className="text-slate-500 font-bold mb-1">Global Pipeline Collapse (Locked)</h3>
                <p className="text-xs text-slate-500">Simulates complete conversion failure across 3 geographic sales regions.</p>
              </div>
            </div>
          </div>
          
          <div className="mt-8 border-t border-slate-800 pt-6">
            <button 
              onClick={autoFix} disabled={fixing || logs.length === 0}
              className="w-full py-4 text-sm font-bold bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:bg-slate-800 transition-colors uppercase tracking-widest text-white rounded-xl shadow-lg glow"
            >
              {fixing ? "Deploying Countermeasures..." : "Deploy Auto-Healing Subsystem"}
            </button>
          </div>
        </div>

        {/* Live Lab Console */}
        <div className="bg-slate-950 border border-slate-800 rounded-2xl flex flex-col overflow-hidden font-mono shadow-2xl">
          <div className="px-5 py-3 bg-slate-900 border-b border-slate-800 flex justify-between items-center">
            <h3 className="text-xs font-bold text-slate-400 tracking-wider">LAB TERMINAL OUTPUT</h3>
            <span className="flex items-center gap-2 text-xs text-emerald-500"><Activity className="w-3 h-3 animate-pulse"/> Listening</span>
          </div>
          <div className="p-4 overflow-y-auto flex-1 h-[500px]">
             {logs.length === 0 ? (
               <div className="h-full flex flex-col items-center justify-center text-slate-600 text-sm">
                 <Terminal className="w-8 h-8 mb-3 opacity-20" />
                 Awaiting Disaster Simulation...
               </div>
             ) : (
                <div className="space-y-3">
                  <AnimatePresence>
                    {logs.map((log, i) => (
                      <motion.div initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} key={i} className="text-sm">
                        <span className={`font-bold mr-2 ${log.step === 'ANOMALY' || log.status === 'WARN' ? 'text-rose-500' : 'text-blue-400'}`}>[{log.step}]</span>
                        <span className="text-slate-300">{log.details || log.data || JSON.stringify(log)}</span>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </div>
             )}
          </div>
        </div>
      </div>
    </div>
  );
}
