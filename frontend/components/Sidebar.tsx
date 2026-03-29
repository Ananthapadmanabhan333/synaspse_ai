"use client";

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, Building2, BrainCircuit, ShieldCheck, Workflow, FileTerminal, Zap } from 'lucide-react';
import { motion } from 'framer-motion';

const NAV_ITEMS = [
  { name: 'Dashboard', href: '/', icon: LayoutDashboard },
  { name: 'Enterprise Setup', href: '/setup', icon: Building2 },
  { name: 'Decision Engine', href: '/decision', icon: BrainCircuit },
  { name: 'Audit & Compliance', href: '/audit', icon: ShieldCheck },
  { name: 'Workflow Automation', href: '/automate', icon: Workflow },
  { name: 'Simulation Lab', href: '/lab', icon: FileTerminal },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <div className="w-64 h-screen bg-[#070b14] border-r border-slate-800 flex flex-col fixed left-0 top-0 shadow-2xl z-50">
      <div className="p-6 border-b border-slate-800 flex items-center gap-3">
        <div className="p-2 bg-blue-600/10 border border-blue-500/30 rounded-lg glow">
          <Zap className="text-blue-400 w-5 h-5" />
        </div>
        <div>
          <h1 className="font-extrabold text-white text-lg tracking-tight">Synapse AI</h1>
          <p className="text-[10px] uppercase tracking-widest text-slate-500 font-bold">Enterprise OS</p>
        </div>
      </div>

      <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link key={item.name} href={item.href} className="block relative">
              {isActive && (
                <motion.div
                  layoutId="sidebar-active"
                  className="absolute inset-0 bg-slate-800/60 rounded-xl"
                  initial={false}
                  transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                />
              )}
              <div className={`relative flex items-center gap-3 p-3 rounded-xl transition-colors z-10 ${isActive ? 'text-white' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/30'}`}>
                <item.icon className="w-5 h-5" />
                <span className="font-semibold text-sm">{item.name}</span>
              </div>
            </Link>
          );
        })}
      </nav>

      <div className="p-6 border-t border-slate-800">
        <div className="text-xs text-slate-500 flex items-center justify-between">
          <span>System Status</span>
          <span className="flex items-center gap-1.5"><span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span> Online</span>
        </div>
      </div>
    </div>
  );
}
