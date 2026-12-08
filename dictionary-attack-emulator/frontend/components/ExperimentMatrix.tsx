"use client";

import React, { useState } from "react";
import { GitCompare, Play, CheckCircle, XCircle, ShieldCheck, Zap, ArrowRight } from "lucide-react";
import { runExperimentSuite } from "@/services/api";

export default function ExperimentMatrix({ onSuiteCompleted }: { onSuiteCompleted?: () => void }) {
  const [running, setRunning] = useState(false);
  const [suiteResults, setSuiteResults] = useState<any[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  const scenarios = [
    {
      id: "baseline",
      name: "Scenario A: Baseline (No Defenses)",
      desc: "Raw authentication endpoint with zero throttling or lockout.",
      expected: "100% Vulnerable: Dictionary will crack credentials easily.",
      color: "border-rose-500/30 bg-rose-950/10 text-rose-300",
    },
    {
      id: "ratelimit",
      name: "Scenario B: Rate Limiter Only",
      desc: "Sliding window throttle (5 req / 60s per client IP).",
      expected: "Severe Throttling: HTTP 429 delays attacker dramatically.",
      color: "border-amber-500/30 bg-amber-950/10 text-amber-300",
    },
    {
      id: "lockout",
      name: "Scenario C: Account Lockout Only",
      desc: "Account locks after 3 failed password attempts for 30s.",
      expected: "Intrusion Thwarted: Subsequent candidates blocked by HTTP 423.",
      color: "border-emerald-500/30 bg-emerald-950/10 text-emerald-300",
    },
    {
      id: "fullstack",
      name: "Scenario D: Full Defense Stack",
      desc: "Rate Limiting + Account Lockout + Intrusion Detection System.",
      expected: "Maximum Defense: Multi-layered containment & IP quarantine.",
      color: "border-cyan-500/30 bg-cyan-950/10 text-cyan-300",
    },
  ];

  const handleRunSuite = async () => {
    setRunning(true);
    setError(null);
    try {
      const data = await runExperimentSuite({
        suite_name: "Automated Defense Comparison",
        target_username: "admin",
      });
      if (data && data.results) {
        setSuiteResults(data.results);
        if (onSuiteCompleted) onSuiteCompleted();
      }
    } catch (err: any) {
      setError(err.message || "Failed to execute experiment suite");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Control Banner */}
      <div className="cyber-card p-6 border border-slate-800 rounded-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <GitCompare className="w-5 h-5 text-cyan-400" />
            <h2 className="text-lg font-bold text-white tracking-tight">
              A/B Countermeasure Matrix Benchmark
            </h2>
          </div>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Simulates an identical dictionary attack against 4 distinct security configurations in real time to quantify the defensive efficacy of rate limiting, account lockouts, and IDS detection.
          </p>
        </div>

        <button
          onClick={handleRunSuite}
          disabled={running}
          className="px-5 py-2.5 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-xs font-bold font-mono text-white shadow-lg shadow-cyan-500/20 flex items-center space-x-2 transition-all disabled:opacity-50 shrink-0"
        >
          {running ? (
            <>
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              <span>Executing Matrix...</span>
            </>
          ) : (
            <>
              <Play className="w-4 h-4 fill-white" />
              <span>Run Automated Suite</span>
            </>
          )}
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-950/60 border border-rose-800 text-rose-300 text-xs font-mono">
          {error}
        </div>
      )}

      {/* 4 Quadrants Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {scenarios.map((sc, index) => {
          const result = suiteResults ? suiteResults[index] : null;

          return (
            <div
              key={sc.id}
              className={`p-5 rounded-xl border cyber-card transition-all ${sc.color}`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-mono font-bold tracking-wider uppercase text-slate-300">
                  {sc.name}
                </span>
                {result && (
                  <span
                    className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded-full border ${
                      result.successful_intrusion
                        ? "bg-rose-950 text-rose-300 border-rose-700"
                        : "bg-emerald-950 text-emerald-300 border-emerald-700"
                    }`}
                  >
                    {result.successful_intrusion ? "VULNERABLE (CRACKED)" : "PROTECTED (DEFENDED)"}
                  </span>
                )}
              </div>

              <p className="text-xs text-slate-400 mb-3">{sc.desc}</p>

              <div className="p-2.5 rounded-lg bg-slate-950/60 border border-slate-800/80 text-[11px] font-mono text-slate-400 mb-4">
                <span className="text-slate-500 block mb-0.5">Hypothesis / Expected:</span>
                <span>{sc.expected}</span>
              </div>

              {/* Benchmark Results Output */}
              {result ? (
                <div className="pt-3 border-t border-slate-800 space-y-2 font-mono text-xs">
                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div className="p-2 rounded bg-slate-900 border border-slate-800">
                      <span className="text-[10px] text-slate-500 block">Total Attempts</span>
                      <span className="font-bold text-white">{result.total_attempts}</span>
                    </div>
                    <div className="p-2 rounded bg-slate-900 border border-slate-800">
                      <span className="text-[10px] text-slate-500 block">Duration</span>
                      <span className="font-bold text-white">{result.duration_seconds}s</span>
                    </div>
                    <div className="p-2 rounded bg-slate-900 border border-slate-800">
                      <span className="text-[10px] text-slate-500 block">Blocked Hits</span>
                      <span className="font-bold text-amber-400">
                        {result.blocked_rate_limited + result.blocked_lockout + result.blocked_ids}
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1">
                    <span>Intrusion Status:</span>
                    <span className={result.successful_intrusion ? "text-rose-400 font-bold" : "text-emerald-400 font-bold"}>
                      {result.successful_intrusion ? `Cracked ("${result.cracked_password}")` : "Attacker Blocked Successfully"}
                    </span>
                  </div>
                </div>
              ) : (
                <div className="pt-3 border-t border-slate-800/60 text-center text-xs font-mono text-slate-500">
                  Awaiting benchmark execution...
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
