"use client";

import React, { useState, useEffect } from "react";
import { BarChart3, Download, Trash2, RefreshCw, CheckCircle, XCircle } from "lucide-react";
import { fetchExperiments, deleteExperiment } from "@/services/api";

export default function MetricsTable() {
  const [experiments, setExperiments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchExperiments(30);
      if (res && res.experiments) {
        setExperiments(res.experiments);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleDelete = async (id: number) => {
    try {
      await deleteExperiment(id);
      setExperiments((prev) => prev.filter((item) => item.id !== id));
    } catch (e) {
      console.error(e);
    }
  };

  const handleExportCSV = () => {
    if (!experiments.length) return;
    const headers = [
      "ID",
      "Scenario",
      "Timestamp",
      "Total Attempts",
      "Intrusion Cracked",
      "Cracked Password",
      "Duration (s)",
      "Attempts/sec",
      "Blocked RateLimit",
      "Blocked Lockout",
      "Blocked IDS",
    ];
    const rows = experiments.map((e) => [
      e.id,
      `"${e.scenario || e.experiment_name}"`,
      `"${e.timestamp}"`,
      e.total_attempts,
      e.successful_intrusion ? "YES" : "NO",
      `"${e.cracked_password || ""}"`,
      e.duration_seconds,
      e.attempts_per_second,
      e.blocked_rate_limited,
      e.blocked_lockout,
      e.blocked_ids,
    ]);

    const csvContent =
      "data:text/csv;charset=utf-8," +
      [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `attack_experiments_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="cyber-card border border-slate-800 rounded-xl overflow-hidden">
      <div className="p-5 border-b border-slate-800 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
        <div className="flex items-center space-x-2">
          <BarChart3 className="w-5 h-5 text-cyan-400" />
          <div>
            <h3 className="text-base font-bold text-white tracking-tight">
              Historical Benchmark Experiments
            </h3>
            <p className="text-xs text-slate-400">
              Comparative telemetry recorded from simulated attack runs against varying defense postures.
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={loadData}
            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
            title="Refresh experiments"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
          <button
            onClick={handleExportCSV}
            disabled={experiments.length === 0}
            className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-mono text-cyan-300 border border-slate-700 flex items-center space-x-1.5 disabled:opacity-50"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export CSV</span>
          </button>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs font-mono">
          <thead className="bg-slate-900/90 text-slate-400 border-b border-slate-800 uppercase tracking-wider">
            <tr>
              <th className="p-3">Scenario</th>
              <th className="p-3">Attempts</th>
              <th className="p-3">Intrusion Status</th>
              <th className="p-3">Cracked Secret</th>
              <th className="p-3">Duration</th>
              <th className="p-3">Speed (RPS)</th>
              <th className="p-3">Mitigated</th>
              <th className="p-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {loading ? (
              <tr>
                <td colSpan={8} className="p-6 text-center text-slate-500">
                  Loading experiment telemetry...
                </td>
              </tr>
            ) : experiments.length === 0 ? (
              <tr>
                <td colSpan={8} className="p-6 text-center text-slate-500">
                  No benchmarks logged yet. Run an A/B matrix or attack simulation to populate data.
                </td>
              </tr>
            ) : (
              experiments.map((exp) => {
                const totalMitigated =
                  exp.blocked_rate_limited + exp.blocked_lockout + exp.blocked_ids;
                return (
                  <tr key={exp.id} className="hover:bg-slate-900/40 transition-colors">
                    <td className="p-3 font-semibold text-white">
                      {exp.scenario || exp.experiment_name}
                    </td>
                    <td className="p-3 text-slate-300">{exp.total_attempts}</td>
                    <td className="p-3">
                      {exp.successful_intrusion ? (
                        <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded-full bg-rose-950 text-rose-300 border border-rose-800 text-[10px] font-bold">
                          <XCircle className="w-3 h-3 text-rose-400" />
                          <span>CRACKED</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-800 text-[10px] font-bold">
                          <CheckCircle className="w-3 h-3 text-emerald-400" />
                          <span>DEFENDED</span>
                        </span>
                      )}
                    </td>
                    <td className="p-3 text-cyan-300 font-bold">
                      {exp.cracked_password ? `"${exp.cracked_password}"` : "—"}
                    </td>
                    <td className="p-3 text-slate-300">{exp.duration_seconds}s</td>
                    <td className="p-3 text-slate-300">{exp.attempts_per_second} req/s</td>
                    <td className="p-3">
                      <span className="text-amber-400 font-bold">{totalMitigated}</span>
                      <span className="text-slate-500 text-[10px] ml-1">
                        (RL:{exp.blocked_rate_limited} LO:{exp.blocked_lockout} IDS:{exp.blocked_ids})
                      </span>
                    </td>
                    <td className="p-3 text-right">
                      <button
                        onClick={() => handleDelete(exp.id)}
                        className="p-1 rounded text-slate-500 hover:text-rose-400 hover:bg-slate-800"
                        title="Delete benchmark record"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
