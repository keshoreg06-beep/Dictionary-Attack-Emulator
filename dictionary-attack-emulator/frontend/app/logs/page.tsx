"use client";

import React from "react";
import Link from "next/link";
import { FileText, Sliders, ArrowLeft } from "lucide-react";
import LogTable from "@/components/LogTable";

export default function LogsPage() {
  return (
    <main className="space-y-6">
      <div className="cyber-card p-6 border border-slate-800 rounded-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-mono text-cyan-400 mb-1">
            <FileText className="w-4 h-4" />
            <span>INCIDENT AUDIT // EVENT TELEMETRY</span>
          </div>
          <h1 className="text-2xl font-bold text-white tracking-tight">
            Security & Defense Event Logs
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Complete historical audit trail of authentication attempts, rate limiting hits, account lockout triggers, and IDS anomaly quarantines.
          </p>
        </div>

        <Link
          href="/"
          className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-mono text-cyan-300 border border-slate-700 flex items-center space-x-1.5 transition-colors"
        >
          <Sliders className="w-3.5 h-3.5" />
          <span>Dashboard & Defenses</span>
        </Link>
      </div>

      <LogTable />
    </main>
  );
}
