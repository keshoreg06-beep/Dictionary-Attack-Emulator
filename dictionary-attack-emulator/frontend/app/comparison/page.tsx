"use client";

import React from "react";
import Link from "next/link";
import { BarChart3, ShieldCheck, Zap, GitCompare } from "lucide-react";
import MetricsTable from "@/components/MetricsTable";

export default function ComparisonPage() {
  return (
    <main className="space-y-6">
      <div className="cyber-card p-6 border border-slate-800 rounded-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-mono text-cyan-400 mb-1">
            <BarChart3 className="w-4 h-4" />
            <span>ANALYTICS // COMPARATIVE TELEMETRY</span>
          </div>
          <h1 className="text-2xl font-bold text-white tracking-tight">
            Security Defense Comparison & Analytics
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            In-depth evaluation of attack duration, attempts executed, intrusion outcomes, and mitigation efficacy.
          </p>
        </div>

        <Link
          href="/ab-test"
          className="px-4 py-2 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 text-xs font-mono font-bold text-white shadow-md shadow-cyan-500/20 flex items-center space-x-1.5 transition-colors"
        >
          <GitCompare className="w-3.5 h-3.5" />
          <span>Execute New Matrix</span>
        </Link>
      </div>

      {/* Analytical Takeaways Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 font-mono text-xs">
        <div className="p-4 rounded-xl border border-rose-500/30 bg-rose-950/10 text-slate-300 space-y-1.5">
          <div className="text-rose-400 font-bold flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-rose-400" />
            <span>Baseline Exposure</span>
          </div>
          <p className="text-slate-400 text-[11px]">
            Without rate limiting or lockout, common passwords crack in &lt; 0.5s at throughputs exceeding 100+ attempts/sec.
          </p>
        </div>

        <div className="p-4 rounded-xl border border-amber-500/30 bg-amber-950/10 text-slate-300 space-y-1.5">
          <div className="text-amber-400 font-bold flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-amber-400" />
            <span>Rate Limiting Impact</span>
          </div>
          <p className="text-slate-400 text-[11px]">
            Enforcing a 5-request window throttles brute-force speed by over 95%, making large dictionaries mathematically unviable.
          </p>
        </div>

        <div className="p-4 rounded-xl border border-emerald-500/30 bg-emerald-950/10 text-slate-300 space-y-1.5">
          <div className="text-emerald-400 font-bold flex items-center space-x-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400" />
            <span>Account Lockout & IDS</span>
          </div>
          <p className="text-slate-400 text-[11px]">
            Lockouts immediately freeze target accounts upon 3 failures, reducing breach likelihood to near 0%.
          </p>
        </div>
      </div>

      <MetricsTable />
    </main>
  );
}
