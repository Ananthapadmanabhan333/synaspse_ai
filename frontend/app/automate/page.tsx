"use client";

import { motion } from 'framer-motion';
import { Workflow, Settings2, PlayCircle, Layers, ArrowRight, Zap } from 'lucide-react';

export default function AutomationCanvas() {

  const nodes = [
    { id: 1, label: "Data Ingestion API", x: 10, y: 150, active: true },
    { id: 2, label: "Risk Machine Learning", x: 250, y: 50, active: true },
    { id: 3, label: "LLM Decision Logic", x: 250, y: 250, active: false },
    { id: 4, label: "Deterministic Rules", x: 450, y: 150, active: true },
    { id: 5, label: "Action Execution", x: 700, y: 150, active: true },
    { id: 6, label: "Audit Registry", x: 900, y: 70, active: true },
    { id: 7, label: "Self-Healing Watchdog", x: 900, y: 250, active: true }
  ];

  const edges = [
    { f: 1, t: 2, c: "stroke-emerald-500", animated: true },
    { f: 1, t: 3, c: "stroke-slate-700", animated: false },
    { f: 2, t: 4, c: "stroke-emerald-500", animated: true },
    { f: 3, t: 4, c: "stroke-slate-700", animated: false },
    { f: 4, t: 5, c: "stroke-emerald-500", animated: true },
    { f: 5, t: 6, c: "stroke-emerald-500", animated: true },
    { f: 5, t: 7, c: "stroke-amber-500", animated: true, dashed: true },
  ];

  return (
    <div className="p-10 font-sans max-w-7xl mx-auto h-screen flex flex-col">
      <header className="mb-8 flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight flex items-center gap-3">
            <Workflow className="w-8 h-8 text-indigo-400" /> Pipeline Orchestration
          </h1>
          <p className="text-slate-400 mt-2">Visually map how data traverses agents. Reroute intelligence engines directly.</p>
        </div>
        
        <div className="flex gap-3">
          <button className="flex items-center gap-2 bg-slate-900 border border-slate-700 px-4 py-2 rounded-lg text-sm text-white hover:bg-slate-800 transition-colors">
            <Settings2 className="w-4 h-4 text-blue-400"/> Graph Configuration
          </button>
          <button className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded-lg text-sm font-bold shadow-lg glow">
            <PlayCircle className="w-4 h-4"/> Test Pipeline Flow
          </button>
        </div>
      </header>

      <div className="flex-1 bg-slate-950 border border-slate-800 rounded-2xl relative overflow-hidden shadow-2xl flex">
        
        {/* Canvas Background */}
        <div className="absolute inset-0 z-0 opacity-20 pointer-events-none" 
             style={{ backgroundImage: 'radial-gradient(#475569 1px, transparent 1px)', backgroundSize: '32px 32px' }} />

        {/* Node Graph */}
        <div className="flex-1 relative z-10 m-6">
          <svg className="absolute inset-0 w-full h-full" style={{ minWidth: 1000 }}>
             {edges.map((e, i) => {
               const n1 = nodes.find(n => n.id === e.f);
               const n2 = nodes.find(n => n.id === e.t);
               if(!n1 || !n2) return null;
               
               const x1 = n1.x + 80; const y1 = n1.y + 40;
               const x2 = n2.x; const y2 = n2.y + 40;
               const path = `M ${x1} ${y1} C ${(x1+x2)/2} ${y1}, ${(x1+x2)/2} ${y2}, ${x2} ${y2}`;
               
               return (
                 <g key={i}>
                   <path d={path} fill="none" strokeWidth={2} className={`${e.c} ${e.dashed ? 'stroke-dasharray-4' : ''} opacity-40`} />
                   {e.animated && (
                     <circle cx="0" cy="0" r="4" fill="#10b981" className="glow">
                       <animateMotion dur="2s" repeatCount="indefinite" path={path} />
                     </circle>
                   )}
                 </g>
               )
             })}
          </svg>

          {nodes.map(node => (
             <motion.div drag dragMomentum={false}
               key={node.id}
               className={`absolute w-44 rounded-xl border flex flex-col items-center justify-center p-4 cursor-grab active:cursor-grabbing backdrop-blur-md shadow-lg transition-colors ${node.active ? 'bg-slate-900 border-indigo-500 shadow-indigo-500/20' : 'bg-slate-950/80 border-slate-800 opacity-60 hover:opacity-100'}`}
               style={{ left: node.x, top: node.y }}
             >
               <Layers className={`w-6 h-6 mb-2 ${node.active ? 'text-indigo-400' : 'text-slate-600'}`} />
               <span className={`text-xs font-bold text-center ${node.active ? 'text-white' : 'text-slate-500'}`}>{node.label}</span>
               {node.active && <div className="absolute -top-2 -right-2 w-4 h-4 bg-emerald-500 rounded-full border-4 border-slate-950 animate-pulse glow shadow-emerald-500" />}
             </motion.div>
          ))}
        </div>

        {/* Sidebar Logic Panel */}
        <div className="w-80 border-l border-slate-800 bg-slate-900/50 p-6 z-10 hidden lg:block overflow-y-auto">
          <h3 className="text-white font-bold mb-6 flex items-center gap-2"><Zap className="w-4 h-4 text-emerald-400"/> AI Routing Matrix</h3>
          <div className="space-y-4">
            <div className="p-4 bg-slate-950 border border-slate-800 rounded-xl">
               <h4 className="text-sm font-bold text-slate-300 mb-1">Latency Rerouting</h4>
               <p className="text-xs text-slate-500 mb-4">If LLM path exceeds 2500ms, route execution back to deterministic ruleset to prevent lockouts.</p>
               <div className="flex items-center justify-between text-xs font-mono text-emerald-500 bg-emerald-500/10 px-2 py-1 rounded">
                  Status: <span>ACTIVE</span>
               </div>
            </div>
            <div className="p-4 bg-slate-950 border border-slate-800 rounded-xl">
               <h4 className="text-sm font-bold text-slate-300 mb-1">Self-Healing Branch</h4>
               <p className="text-xs text-slate-500 mb-4">Triggers when Action Agent encounters 'OperationalError'. Recalibrates database limits.</p>
               <div className="flex items-center justify-between text-xs font-mono text-amber-500 bg-amber-500/10 px-2 py-1 rounded">
                  Status: <span className="animate-pulse">STANDBY</span>
               </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
