"use client";

import React, { useState, useEffect } from "react";
import { Shield, ShieldAlert, ShieldCheck, UserCheck, AlertTriangle } from "lucide-react";
import { fetchDashboardSummary } from "@/services/api";

export default function SecurityStatus() {
  const [summary, setSummary] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardSummary()
      .then((data) => setSummary(data))
      .catch((e) => console.error(e))
      .finally(() => setLoading(false));
  }, []);

  const defenseScore = summary?.defense_score ?? 0;
  const posture = summary?.system_posture ?? "ANALYZING...";

  const getScoreColor = (score: number) => {
    if (score === 100) return "text-emerald-400 border-emerald-500/40 bg-emerald-950/40";
    if (score >= 33) return "text-amber-400 border-amber-500/40 bg-amber-950/40";
    return "text-rose-400 border-rose-500/40 bg-rose-950/40";
  };

  return (
    <div className="cyber-card p-5 border border-slate-800 rounded-xl space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Shield className="w-5 h-5 text-cyan-400" />
          <h3 className="text-sm font-bold text-white tracking-wide">System Defense Posture</h3>
        </div>
        <span className={`text-xs font-mono font-bold px-2.5 py-1 rounded-full border ${getScoreColor(defenseScore)}`}>
          {posture}
        </span>
      </div>

      {/* Readiness Meter */}
      <div>
        <div className="flex justify-between text-xs font-mono text-slate-400 mb-1.5">
          <span>Security Hardening Index</span>
          <span className="text-white font-bold">{defenseScore}%</span>
        </div>
        <div className="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
          <div
            className={`h-full transition-all duration-500 rounded-full ${
              defenseScore === 100
                ? "bg-gradient-to-r from-emerald-500 to-cyan-400"
                : defenseScore >= 33
                ? "bg-gradient-to-r from-amber-500 to-amber-300"
                : "bg-rose-500"
            }`}
            style={{ width: `${defenseScore}%` }}
          />
        </div>
      </div>

      {/* 3 Defenses Status Indicators */}
      <div className="grid grid-cols-3 gap-2 pt-2 text-center font-mono text-xs">
        <div className={`p-2 rounded-lg border ${summary?.defenses?.rate_limiter?.enabled ? "bg-cyan-950/30 border-cyan-500/40 text-cyan-300" : "bg-slate-900 border-slate-800 text-slate-500"}`}>
          <span className="block text-[10px] text-slate-400 uppercase">Rate Limiter</span>
          <span className="font-bold">{summary?.defenses?.rate_limiter?.enabled ? "ACTIVE" : "OFF"}</span>
        </div>

        <div className={`p-2 rounded-lg border ${summary?.defenses?.account_lockout?.enabled ? "bg-emerald-950/30 border-emerald-500/40 text-emerald-300" : "bg-slate-900 border-slate-800 text-slate-500"}`}>
          <span className="block text-[10px] text-slate-400 uppercase">Lockout</span>
          <span className="font-bold">{summary?.defenses?.account_lockout?.enabled ? "ACTIVE" : "OFF"}</span>
        </div>

        <div className={`p-2 rounded-lg border ${summary?.defenses?.ids?.enabled ? "bg-rose-950/30 border-rose-500/40 text-rose-300" : "bg-slate-900 border-slate-800 text-slate-500"}`}>
          <span className="block text-[10px] text-slate-400 uppercase">IDS Sensor</span>
          <span className="font-bold">{summary?.defenses?.ids?.enabled ? "ACTIVE" : "OFF"}</span>
        </div>
      </div>

      <div className="pt-2 border-t border-slate-800/80 flex items-center justify-between text-[11px] font-mono text-slate-400">
        <div className="flex items-center space-x-1.5">
          <UserCheck className="w-3.5 h-3.5 text-cyan-400" />
          <span>Target Subject: <strong className="text-white">admin</strong></span>
        </div>
        <span className="text-slate-500">FastAPI Guard</span>
      </div>
    </div>
  );
}
