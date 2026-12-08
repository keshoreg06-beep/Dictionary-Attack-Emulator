"use client";

import React, { useState, useEffect } from "react";
import { FileText, Search, Filter, Trash2, RefreshCw, Download, ChevronLeft, ChevronRight } from "lucide-react";
import { fetchLogs, clearAllLogs } from "@/services/api";

export default function LogTable() {
  const [logs, setLogs] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  // Filters
  const [searchUser, setSearchUser] = useState("");
  const [selectedStatus, setSelectedStatus] = useState("ALL");
  const [page, setPage] = useState(0);
  const limit = 25;

  const loadLogs = async () => {
    try {
      setLoading(true);
      const res = await fetchLogs({
        limit,
        offset: page * limit,
        status: selectedStatus,
        username: searchUser || undefined,
      });
      if (res) {
        setLogs(res.logs || []);
        setTotal(res.total || 0);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLogs();
  }, [page, selectedStatus]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(0);
    loadLogs();
  };

  const handleClear = async () => {
    if (confirm("Are you sure you want to purge all security audit logs?")) {
      await clearAllLogs();
      setPage(0);
      loadLogs();
    }
  };

  const getStatusBadge = (status: string, http: number) => {
    switch (status) {
      case "SUCCESS":
        return <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 font-bold">200 SUCCESS</span>;
      case "RATE_LIMITED":
        return <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800 font-bold">429 RATE LIMIT</span>;
      case "LOCKED_OUT":
        return <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-300 border border-rose-800 font-bold">423 LOCKED</span>;
      case "IDS_BLOCKED":
        return <span className="px-2 py-0.5 rounded bg-purple-950 text-purple-300 border border-purple-800 font-bold">403 IDS BLOCK</span>;
      default:
        return <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">401 FAILED</span>;
    }
  };

  const totalPages = Math.ceil(total / limit);

  return (
    <div className="cyber-card border border-slate-800 rounded-xl overflow-hidden space-y-4">
      {/* Header & Controls */}
      <div className="p-5 border-b border-slate-800 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <FileText className="w-5 h-5 text-cyan-400" />
            <h3 className="text-base font-bold text-white tracking-tight">Security Audit Trail</h3>
          </div>
          <p className="text-xs text-slate-400 mt-0.5">
            Immutable log of all authentication requests, defense triggers, and anomalous patterns.
          </p>
        </div>

        {/* Filter Controls */}
        <div className="flex flex-wrap items-center gap-2 w-full md:w-auto">
          <form onSubmit={handleSearchSubmit} className="relative flex-1 sm:w-48">
            <input
              type="text"
              placeholder="Search user..."
              value={searchUser}
              onChange={(e) => setSearchUser(e.target.value)}
              className="w-full pl-7 pr-2 py-1.5 bg-slate-900 border border-slate-700 rounded-lg text-xs font-mono text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
            />
            <Search className="w-3.5 h-3.5 text-slate-500 absolute left-2 top-2.5" />
          </form>

          <select
            value={selectedStatus}
            onChange={(e) => {
              setSelectedStatus(e.target.value);
              setPage(0);
            }}
            className="px-2.5 py-1.5 bg-slate-900 border border-slate-700 rounded-lg text-xs font-mono text-slate-300 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Events</option>
            <option value="SUCCESS">Success Only (200)</option>
            <option value="FAILED">Failed Only (401)</option>
            <option value="RATE_LIMITED">Rate Limited (429)</option>
            <option value="LOCKED_OUT">Locked Out (423)</option>
            <option value="IDS_BLOCKED">IDS Blocked (403)</option>
          </select>

          <button
            onClick={loadLogs}
            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
            title="Reload logs"
          >
            <RefreshCw className="w-4 h-4" />
          </button>

          <button
            onClick={handleClear}
            className="p-1.5 rounded-lg bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-800"
            title="Purge logs"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs font-mono">
          <thead className="bg-slate-900/90 text-slate-400 border-b border-slate-800 uppercase tracking-wider">
            <tr>
              <th className="p-3">Timestamp</th>
              <th className="p-3">Client IP</th>
              <th className="p-3">Subject User</th>
              <th className="p-3">Attempted Password</th>
              <th className="p-3">Status</th>
              <th className="p-3">Defense Trigger</th>
              <th className="p-3">Details</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60">
            {loading ? (
              <tr>
                <td colSpan={7} className="p-8 text-center text-slate-500">
                  Querying security event stream...
                </td>
              </tr>
            ) : logs.length === 0 ? (
              <tr>
                <td colSpan={7} className="p-8 text-center text-slate-500">
                  No security audit events recorded matching current filters.
                </td>
              </tr>
            ) : (
              logs.map((log) => (
                <tr key={log.id} className="hover:bg-slate-900/50 transition-colors">
                  <td className="p-3 text-slate-400 whitespace-nowrap">
                    {new Date(log.timestamp).toLocaleString()}
                  </td>
                  <td className="p-3 text-cyan-400">{log.ip_address}</td>
                  <td className="p-3 text-white font-semibold">{log.username}</td>
                  <td className="p-3 text-slate-300">
                    <span className="bg-slate-900 px-1.5 py-0.5 rounded border border-slate-800">
                      "{log.password_attempted}"
                    </span>
                  </td>
                  <td className="p-3">{getStatusBadge(log.status, log.http_status)}</td>
                  <td className="p-3">
                    {log.defense_trigger ? (
                      <span className="text-amber-300 font-bold">⚡ {log.defense_trigger}</span>
                    ) : (
                      <span className="text-slate-600">—</span>
                    )}
                  </td>
                  <td className="p-3 text-slate-400 max-w-xs truncate" title={log.details || ""}>
                    {log.details || "—"}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Footer */}
      <div className="p-4 border-t border-slate-800 flex items-center justify-between text-xs font-mono text-slate-400">
        <div>
          Showing page <strong>{page + 1}</strong> of <strong>{totalPages || 1}</strong> ({total} total entries)
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setPage((p) => Math.max(0, p - 1))}
            disabled={page === 0}
            className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 disabled:opacity-40"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <button
            onClick={() => setPage((p) => (p + 1 < totalPages ? p + 1 : p))}
            disabled={page + 1 >= totalPages}
            className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 disabled:opacity-40"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
