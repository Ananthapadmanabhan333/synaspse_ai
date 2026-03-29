"use client";

import { useState } from 'react';
import { motion } from 'framer-motion';
import { Save, Building2, UploadCloud, RefreshCcw } from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

export default function EnterpriseSetup() {
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState('');
  
  const [profile, setProfile] = useState({
    companyName: 'NovaTech Industries',
    industryType: 'SaaS & Logistics',
    monthlyBudget: 500000,
  });

  const saveProfile = async () => {
    setLoading(true);
    // Simulate save to backend
    await new Promise(r => setTimeout(r, 1000));
    setToast('Enterprise Profile Synced Automatically to Data Warehouse');
    setTimeout(() => setToast(''), 4000);
    setLoading(false);
  };

  const loadDemoData = async () => {
    setLoading(true);
    try {
      await fetch(`${API_BASE}/reset-db`, { method: "POST" });
      setToast('Simulated Seed Data Loaded Successfully');
      setTimeout(() => setToast(''), 4000);
    } catch (e) {
        console.error(e);
    }
    setLoading(false);
  };

  return (
    <div className="p-10 font-sans max-w-5xl mx-auto">
      <header className="mb-10">
        <h1 className="text-3xl font-extrabold text-white tracking-tight flex items-center gap-3">
          <Building2 className="w-8 h-8 text-blue-500" /> Enterprise Configuration
        </h1>
        <p className="text-slate-400 mt-2">Map your organizational metadata directly into Synapse AI's brain.</p>
      </header>

      {toast && (
        <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} 
          className="p-4 mb-6 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 font-medium">
          {toast}
        </motion.div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div className="bg-slate-900/50 border border-slate-800 rounded-2xl p-6">
          <h2 className="text-xl font-bold text-white mb-6">Identity & Policy</h2>
          
          <div className="space-y-5">
            <div>
              <label className="block text-xs uppercase tracking-widest font-bold text-slate-500 mb-2">Company Name</label>
              <input type="text" value={profile.companyName} onChange={e => setProfile({...profile, companyName: e.target.value})}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-200 focus:outline-none focus:border-blue-500" />
            </div>
            <div>
              <label className="block text-xs uppercase tracking-widest font-bold text-slate-500 mb-2">Industry Sector</label>
              <input type="text" value={profile.industryType} onChange={e => setProfile({...profile, industryType: e.target.value})}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-200 focus:outline-none focus:border-blue-500" />
            </div>
            <div>
              <label className="block text-xs uppercase tracking-widest font-bold text-slate-500 mb-2">Global Monthly Budget (USD)</label>
              <input type="number" value={profile.monthlyBudget} onChange={e => setProfile({...profile, monthlyBudget: parseInt(e.target.value)})}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-slate-200 focus:outline-none focus:border-blue-500" />
            </div>
            
            <button onClick={saveProfile} disabled={loading} className="w-full mt-6 flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-500 text-white py-3 rounded-xl font-bold transition-all shadow-lg glow">
              {loading ? <RefreshCcw className="w-5 h-5 animate-spin" /> : <Save className="w-5 h-5" />} Save Meta Profile
            </button>
          </div>
        </div>

        <div className="bg-slate-900/50 border border-slate-800 rounded-2xl p-6 flex flex-col">
          <h2 className="text-xl font-bold text-white mb-6">Data Telemetry Injection</h2>
          <p className="text-sm text-slate-400 mb-6">
            Synapse AI relies on real-time organizational feeds to construct decision trees. You can manually upload pipeline snapshots or sync demo simulation files.
          </p>
          
          <div className="flex-1 border-2 border-dashed border-slate-700/50 rounded-xl flex flex-col items-center justify-center p-8 bg-slate-950/30">
            <UploadCloud className="w-12 h-12 text-blue-500/50 mb-4" />
            <h3 className="text-white font-bold mb-1">Drag & Drop SQL Dumps</h3>
            <p className="text-xs text-slate-500 text-center">Supports .CSV, .JSON integrations for Logistics, Sales, & Vendor Tables</p>
          </div>

          <button onClick={loadDemoData} disabled={loading} className="w-full mt-6 flex items-center justify-center gap-2 bg-slate-800 hover:bg-slate-700 text-slate-200 py-3 rounded-xl font-bold border border-slate-700 transition-all">
            <RefreshCcw className="w-4 h-4" /> Sync Automated Demo Pack
          </button>
        </div>
      </div>
    </div>
  );
}
