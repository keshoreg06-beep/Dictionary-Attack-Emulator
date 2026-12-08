"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { Activity, Flame, Shield, ShieldCheck, ShieldAlert, BarChart3, Key, Terminal, ArrowRight, RefreshCw } from "lucide-react";
import DashboardCard from "@/components/DashboardCard";
import DefenseTogglePanel from "@/components/DefenseTogglePanel";
import SecurityStatus from "@/components/SecurityStatus";
import AttackChart from "@/components/AttackChart";
import { fetchDashboardSummary, fetchLogStats } from "@/services/api";

export default function DashboardPage() {
  const [summary, setSummary] = useState<any>(null);
  const [logStats, setLogStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      setLoading(true);
      const [sum, stats] = await Promise.all([
        fetchDashboardSummary(),
        fetchLogStats().catch(() => null),
      ]);
      setSummary(sum);
      setLogStats(stats);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  return (
    <main className="space-y-6">
      {/* Hero Welcome & Quick Launch */}
      <div className="cyber-card p-6 border border-slate-800 rounded-2xl relative overflow-hidden bg-gradient-to-r from-slate-950 via-[#0a0f1d] to-slate-900">
        <div className="absolute top-0 right-0 w-96 h-96 bg-cyan-500/5 rounded-full blur-3xl pointer-events-none" />
        
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-4 relative z-10">
          <div>
            <div className="flex items-center space-x-2 text-xs font-mono text-cyan-400 mb-2">
              <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
              <span>COMMAND DASHBOARD // THREAT TELEMETRY</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Dictionary Attack & Defense Emulator
            </h1>
            <p className="text-sm text-slate-400 mt-1 max-w-2xl">
              Real-time cyber warfare testing laboratory. Configure brute-force dictionary attacks against hardened authentication services to analyze rate limiting, account lockouts, and IDS effectiveness.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <Link
              href="/attack"
              className="px-4 py-2 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-bold text-xs font-mono shadow-md shadow-cyan-500/20 flex items-center space-x-1.5 transition-all"
            >
              <Flame className="w-3.5 h-3.5" />
              <span>Launch Attack</span>
            </Link>
            <Link
              href="/ab-test"
              className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700 font-mono text-xs flex items-center space-x-1.5 transition-all"
            >
              <BarChart3 className="w-3.5 h-3.5" />
              <span>A/B Matrix</span>
            </Link>
            <button
              onClick={loadData}
              className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
              title="Refresh telemetry"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <DashboardCard
          title="Total Reqs Logged"
          value={summary?.total_requests ?? 0}
          subtitle="Authentication attempts"
          icon={Activity}
          glowColor="cyan"
          trend="+ Live Telemetry"
        />
        <DashboardCard
          title="Intrusion Rate"
          value={`${summary?.success_rate ?? 0}%`}
          subtitle={`${summary?.successful_intrusions ?? 0} breached`}
          icon={Flame}
          glowColor="rose"
          badge="TARGET ADMIN"
        />
        <DashboardCard
          title="Mitigated Requests"
          value={summary?.total_blocked ?? 0}
          subtitle={`${summary?.mitigation_rate ?? 0}% blocked`}
          icon={ShieldCheck}
          glowColor="emerald"
          badge="DEFENSE ACTIVE"
        />
        <DashboardCard
          title="Security Hardening"
          value={`${summary?.defense_score ?? 0}%`}
          subtitle={summary?.system_posture ?? "VULNERABLE"}
          icon={Shield}
          glowColor="amber"
          trend="Score"
        />
      </div>

      {/* Active Defense Control Switchboard */}
      <DefenseTogglePanel onUpdate={loadData} />

      {/* Two Column Layout: Analytics Chart + Security Posture */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <AttackChart
            stats={
              logStats?.breakdown
                ? {
                    total: logStats.total_events || 1,
                    success: logStats.breakdown.SUCCESS || 0,
                    failed: logStats.breakdown.FAILED || 0,
                    rateLimited: logStats.breakdown.RATE_LIMITED || 0,
                    lockedOut: logStats.breakdown.LOCKED_OUT || 0,
                    idsBlocked: logStats.breakdown.IDS_BLOCKED || 0,
                  }
                : undefined
            }
          />
        </div>
        <div className="space-y-6">
          <SecurityStatus />
          
          {/* Quick Lab Links Card */}
          <div className="cyber-card p-5 border border-slate-800 rounded-xl space-y-3 font-mono text-xs">
            <h4 className="font-bold text-slate-200 uppercase tracking-wider text-[11px]">
              Cybersecurity Modules
            </h4>
            <div className="space-y-2">
              <Link
                href="/monitor"
                className="p-2.5 rounded-lg bg-slate-900/80 hover:bg-slate-800 border border-slate-800 flex items-center justify-between group transition-colors"
              >
                <div className="flex items-center space-x-2">
                  <Terminal className="w-4 h-4 text-cyan-400" />
                  <span className="text-slate-300 group-hover:text-white">Live Event Monitor</span>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-500 group-hover:text-cyan-400 group-hover:translate-x-0.5 transition-transform" />
              </Link>
              <Link
                href="/offline"
                className="p-2.5 rounded-lg bg-slate-900/80 hover:bg-slate-800 border border-slate-800 flex items-center justify-between group transition-colors"
              >
                <div className="flex items-center space-x-2">
                  <Key className="w-4 h-4 text-emerald-400" />
                  <span className="text-slate-300 group-hover:text-white">Offline Hash Cracking Lab</span>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-500 group-hover:text-emerald-400 group-hover:translate-x-0.5 transition-transform" />
              </Link>
              <Link
                href="/logs"
                className="p-2.5 rounded-lg bg-slate-900/80 hover:bg-slate-800 border border-slate-800 flex items-center justify-between group transition-colors"
              >
                <div className="flex items-center space-x-2">
                  <Activity className="w-4 h-4 text-amber-400" />
                  <span className="text-slate-300 group-hover:text-white">Audit Log Stream</span>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-500 group-hover:text-amber-400 group-hover:translate-x-0.5 transition-transform" />
              </Link>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
