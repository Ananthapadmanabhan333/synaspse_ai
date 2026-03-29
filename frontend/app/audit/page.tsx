"use client";

import { useState, useEffect } from 'react';
import { ShieldCheck, Download, Search, AlertCircle, FileText } from 'lucide-react';
import { motion } from 'framer-motion';

const API_BASE = 'http://localhost:8000/api';

export default function AuditCompliance() {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${API_BASE}/data`)
      .then(res => res.json())
      .then(data => {
        setLogs(data.audit_logs || []);
        setLoading(false);
      });
  }, []);

  const downloadPDF = () => {
    alert("Simulating PDF Generation: Synapse_AI_Compliance_Report.pdf");
  };

  return (
    <div className="p-10 font-sans max-w-7xl mx-auto h-screen flex flex-col">
      <header className="mb-8 flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight flex items-center gap-3">
            <ShieldCheck className="w-8 h-8 text-emerald-500" /> Audit & Compliance Logs
          </h1>
          <p className="text-slate-400 mt-2">Immutable timeline of every AI agent action, impact calculation, and self-healing resolution.</p>
        </div>
        
        <button onClick={downloadPDF} className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 px-4 py-2 rounded-lg text-sm font-bold text-white transition-all shadow-lg text-emerald-400 border-emerald-500/20 glow">
          <Download className="w-4 h-4" /> Export SEC/GDPR Report
        </button>
      </header>

      <div className="flex-1 bg-slate-900/50 border border-slate-800 rounded-2xl overflow-hidden flex flex-col shadow-2xl relative">
        <div className="px-6 py-4 border-b border-slate-800 bg-slate-950 flex items-center gap-4">
           <div className="p-2 bg-slate-800 text-slate-400 rounded-lg"><Search className="w-4 h-4"/></div>
           <input type="text" placeholder="Search trace logs by Agent, Target, or Phase..." className="bg-transparent border-none text-sm text-slate-300 w-full focus:outline-none placeholder-slate-600" />
        </div>

        <div className="flex-1 overflow-y-auto p-6 scroll-smooth">
          {loading ? (
            <div className="h-full flex items-center justify-center text-slate-500 animate-pulse font-mono flex-col gap-2">
               <ShieldCheck className="w-8 h-8 opacity-50" />
               <p>Decrypting Immutable Event Chains...</p>
            </div>
          ) : logs.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-slate-500 gap-3 border-2 border-dashed border-slate-800 rounded-xl p-10">
               <AlertCircle className="w-10 h-10 opacity-50 text-slate-400" />
               <p className="text-sm font-medium">No actions audited natively. Awaiting orchestration execution layer.</p>
            </div>
          ) : (
            <div className="border-l-2 border-slate-800 ml-4 space-y-8 pb-10">
               {logs.map((log, i) => (
                 <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.05 }}
                   key={i} className="relative pl-8 group"
                 >
                   <div className="absolute left-[-9px] top-1 w-4 h-4 rounded-full border-4 border-slate-900 bg-emerald-500 group-hover:scale-150 transition-all glow shadow-emerald-500/50" />
                   
                   <div className="bg-slate-950 border border-slate-800 rounded-xl p-5 hover:border-slate-700 transition-colors">
                     <div className="flex justify-between items-start mb-2">
                       <span className="text-xs font-bold text-slate-400 uppercase tracking-widest px-2 py-1 bg-slate-800 rounded">{log[2]}</span>
                       <span className="text-xs font-mono text-slate-500">{new Date(log[1] * 1000).toLocaleString()}</span>
                     </div>
                     <h3 className="text-white font-medium text-sm leading-relaxed mb-3">{log[3]}</h3>
                     
                     {(log[4] > 0 || log[5]) && (
                       <div className="mt-4 pt-4 border-t border-slate-800/50 flex flex-col gap-2">
                         {log[4] > 0 && <span className="text-xs text-emerald-400 font-mono">FINANCIAL IMPACT: +₹{log[4].toLocaleString()}</span>}
                         {log[5] && <div className="text-xs text-slate-400 flex items-start gap-2"><FileText className="w-3 h-3 text-slate-500 mt-0.5" /> <span className="flex-1">{log[5]}</span></div>}
                       </div>
                     )}
                   </div>
                 </motion.div>
               ))}
               
               <div className="relative pl-8">
                  <div className="absolute left-[-9px] top-1 w-4 h-4 rounded-full border-4 border-slate-900 bg-slate-800" />
                  <div className="text-xs font-bold text-slate-600 uppercase tracking-widest pt-1">Beginning of Logging Feed</div>
               </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
