"use client";

import React from "react";
import Link from "next/link";
import { Terminal, Flame, Sliders, ArrowLeft } from "lucide-react";
import AttackMonitor from "@/components/AttackMonitor";

export default function MonitorPage() {
  return (
    <main className="space-y-6">
      <div className="cyber-card p-6 border border-slate-800 rounded-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-mono text-cyan-400 mb-1">
            <Terminal className="w-4 h-4" />
            <span>REAL-TIME TELEMETRY STREAM</span>
          </div>
          <h1 className="text-2xl font-bold text-white tracking-tight">
            Live Attack & Defense Monitor
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Real-time streaming event bus capturing each dictionary attempt, defense intercept, latency, and HTTP response.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <Link
            href="/attack"
            className="px-3.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-mono text-slate-300 border border-slate-700 flex items-center space-x-1.5 transition-colors"
          >
            <Flame className="w-3.5 h-3.5 text-rose-400" />
            <span>Configure Attack</span>
          </Link>
          <Link
            href="/"
            className="px-3.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-mono text-cyan-300 border border-slate-700 flex items-center space-x-1.5 transition-colors"
          >
            <Sliders className="w-3.5 h-3.5" />
            <span>Defense Switchboard</span>
          </Link>
        </div>
      </div>

      <AttackMonitor />
    </main>
  );
}
