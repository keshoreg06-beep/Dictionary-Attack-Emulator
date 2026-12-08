"use client";

import React from "react";
import { ShieldCheck, Flame, Ban, Lock, ShieldAlert } from "lucide-react";

interface AttackChartProps {
  stats?: {
    total: number;
    success: number;
    failed: number;
    rateLimited: number;
    lockedOut: number;
    idsBlocked: number;
  };
}

export default function AttackChart({ stats }: AttackChartProps) {
  const data = stats || {
    total: 100,
    success: 5,
    failed: 65,
    rateLimited: 18,
    lockedOut: 8,
    idsBlocked: 4,
  };

  const total = Math.max(1, data.total);
  const successPct = ((data.success / total) * 100).toFixed(1);
  const failedPct = ((data.failed / total) * 100).toFixed(1);
  const rateLimitPct = ((data.rateLimited / total) * 100).toFixed(1);
  const lockoutPct = ((data.lockedOut / total) * 100).toFixed(1);
  const idsPct = ((data.idsBlocked / total) * 100).toFixed(1);

  const totalBlocked = data.rateLimited + data.lockedOut + data.idsBlocked;
  const mitigationRate = ((totalBlocked / total) * 100).toFixed(1);

  return (
    <div className="cyber-card p-6 border border-slate-800 rounded-xl space-y-6">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 pb-4 border-b border-slate-800">
        <div>
          <h3 className="text-base font-bold text-white tracking-tight flex items-center space-x-2">
            <Flame className="w-4 h-4 text-cyan-400" />
            <span>Attack Distribution & Defense Mitigation Analytics</span>
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">
            Real-time outcome proportion of simulated requests across active defensive barriers.
          </p>
        </div>

        <div className="flex items-center space-x-2 text-xs font-mono">
          <span className="text-slate-400">Mitigation Ratio:</span>
          <span className="text-cyan-400 font-bold bg-cyan-950 px-2 py-0.5 rounded border border-cyan-800">
            {mitigationRate}%
          </span>
        </div>
      </div>

      {/* Multi-Segment Proportion Bar */}
      <div className="space-y-2">
        <div className="h-4 w-full bg-slate-900 rounded-full overflow-hidden flex border border-slate-700/60 p-[1px]">
          <div
            style={{ width: `${successPct}%` }}
            className="h-full bg-emerald-500 rounded-l transition-all duration-500 hover:opacity-80"
            title={`Intrusion Success: ${successPct}%`}
          />
          <div
            style={{ width: `${failedPct}%` }}
            className="h-full bg-slate-600 transition-all duration-500 hover:opacity-80"
            title={`Auth Failed: ${failedPct}%`}
          />
          <div
            style={{ width: `${rateLimitPct}%` }}
            className="h-full bg-amber-500 transition-all duration-500 hover:opacity-80"
            title={`Rate Limited: ${rateLimitPct}%`}
          />
          <div
            style={{ width: `${lockoutPct}%` }}
            className="h-full bg-rose-500 transition-all duration-500 hover:opacity-80"
            title={`Account Locked: ${lockoutPct}%`}
          />
          <div
            style={{ width: `${idsPct}%` }}
            className="h-full bg-purple-500 rounded-r transition-all duration-500 hover:opacity-80"
            title={`IDS Blocked: ${idsPct}%`}
          />
        </div>

        <div className="flex flex-wrap items-center justify-between text-[11px] font-mono text-slate-400 pt-1">
          <span>0%</span>
          <span>50%</span>
          <span>100% Volume</span>
        </div>
      </div>

      {/* Metrics Breakdown Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 font-mono text-xs">
        <div className="p-3 rounded-lg bg-slate-900/80 border border-emerald-500/30">
          <div className="flex items-center space-x-1.5 text-emerald-400 mb-1">
            <span className="w-2 h-2 rounded-full bg-emerald-400 inline-block" />
            <span className="font-semibold">Cracked</span>
          </div>
          <p className="text-lg font-bold text-white">{data.success}</p>
          <span className="text-[10px] text-slate-400">{successPct}%</span>
        </div>

        <div className="p-3 rounded-lg bg-slate-900/80 border border-slate-700">
          <div className="flex items-center space-x-1.5 text-slate-400 mb-1">
            <span className="w-2 h-2 rounded-full bg-slate-500 inline-block" />
            <span className="font-semibold">Failed</span>
          </div>
          <p className="text-lg font-bold text-white">{data.failed}</p>
          <span className="text-[10px] text-slate-400">{failedPct}%</span>
        </div>

        <div className="p-3 rounded-lg bg-slate-900/80 border border-amber-500/30">
          <div className="flex items-center space-x-1.5 text-amber-400 mb-1">
            <Ban className="w-3 h-3" />
            <span className="font-semibold">429 RateLimit</span>
          </div>
          <p className="text-lg font-bold text-white">{data.rateLimited}</p>
          <span className="text-[10px] text-slate-400">{rateLimitPct}%</span>
        </div>

        <div className="p-3 rounded-lg bg-slate-900/80 border border-rose-500/30">
          <div className="flex items-center space-x-1.5 text-rose-400 mb-1">
            <Lock className="w-3 h-3" />
            <span className="font-semibold">423 Lockout</span>
          </div>
          <p className="text-lg font-bold text-white">{data.lockedOut}</p>
          <span className="text-[10px] text-slate-400">{lockoutPct}%</span>
        </div>

        <div className="p-3 rounded-lg bg-slate-900/80 border border-purple-500/30">
          <div className="flex items-center space-x-1.5 text-purple-400 mb-1">
            <ShieldAlert className="w-3 h-3" />
            <span className="font-semibold">403 IDS</span>
          </div>
          <p className="text-lg font-bold text-white">{data.idsBlocked}</p>
          <span className="text-[10px] text-slate-400">{idsPct}%</span>
        </div>
      </div>
    </div>
  );
}
