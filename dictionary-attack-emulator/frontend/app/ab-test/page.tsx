"use client";

import React from "react";
import Link from "next/link";
import { GitCompare, BarChart3, ArrowRight } from "lucide-react";
import ExperimentMatrix from "@/components/ExperimentMatrix";

export default function ABTestRunnerPage() {
  return (
    <main className="space-y-6">
      <div className="cyber-card p-6 border border-slate-800 rounded-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-mono text-cyan-400 mb-1">
            <GitCompare className="w-4 h-4" />
            <span>BENCHMARK LAB // A/B MATRIX</span>
          </div>
          <h1 className="text-2xl font-bold text-white tracking-tight">
            Automated A/B Defense Benchmark
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Standardized evaluation comparing attack breach rates across Baseline, Rate-Limiting, Account Lockout, and Full Stack defenses.
          </p>
        </div>

        <Link
          href="/comparison"
          className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-mono text-cyan-300 border border-slate-700 flex items-center space-x-1.5 transition-colors"
        >
          <BarChart3 className="w-3.5 h-3.5" />
          <span>Historical Comparison</span>
        </Link>
      </div>

      <ExperimentMatrix />
    </main>
  );
}
