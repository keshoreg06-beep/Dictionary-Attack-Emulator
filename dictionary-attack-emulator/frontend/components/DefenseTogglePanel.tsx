"use client";

import React, { useState, useEffect } from "react";
import { Shield, ShieldAlert, ShieldCheck, RefreshCw, Sliders, Zap } from "lucide-react";
import { fetchDefenses, updateDefenses, resetDefenses } from "@/services/api";

export default function DefenseTogglePanel({ onUpdate }: { onUpdate?: () => void }) {
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const [rateLimiterEnabled, setRateLimiterEnabled] = useState(false);
  const [rateLimitMax, setRateLimitMax] = useState(5);
  const [rateLimitWindow, setRateLimitWindow] = useState(60);

  const [lockoutEnabled, setLockoutEnabled] = useState(false);
  const [lockoutMaxFailures, setLockoutMaxFailures] = useState(3);
  const [lockoutSeconds, setLockoutSeconds] = useState(30);

  const [idsEnabled, setIdsEnabled] = useState(false);
  const [idsThreshold, setIdsThreshold] = useState(5);
  const [idsAutoBlock, setIdsAutoBlock] = useState(false);

  // Counters
  const [blockedCounts, setBlockedCounts] = useState({ rl: 0, lo: 0, ids: 0 });

  const loadDefenses = async () => {
    try {
      setLoading(true);
      const data = await fetchDefenses();
      if (data) {
        setRateLimiterEnabled(data.rate_limiter?.enabled ?? false);
        setRateLimitMax(data.rate_limiter?.max_requests ?? 5);
        setRateLimitWindow(data.rate_limiter?.window_seconds ?? 60);
        
        setLockoutEnabled(data.account_lockout?.enabled ?? false);
        setLockoutMaxFailures(data.account_lockout?.max_failures ?? 3);
        setLockoutSeconds(data.account_lockout?.lockout_seconds ?? 30);

        setIdsEnabled(data.ids?.enabled ?? false);
        setIdsThreshold(data.ids?.threshold ?? 5);
        setIdsAutoBlock(data.ids?.auto_block ?? false);

        setBlockedCounts({
          rl: data.rate_limiter?.blocked_count ?? 0,
          lo: data.account_lockout?.blocked_count ?? 0,
          ids: data.ids?.blocked_count ?? 0
        });
      }
    } catch (err) {
      console.error("Error loading defenses:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDefenses();
  }, []);

  const handleSave = async () => {
    setSaving(true);
    setMessage(null);
    try {
      await updateDefenses({
        rate_limiter_enabled: rateLimiterEnabled,
        rate_limit_max: rateLimitMax,
        rate_limit_window: rateLimitWindow,
        lockout_enabled: lockoutEnabled,
        lockout_max_failures: lockoutMaxFailures,
        lockout_seconds: lockoutSeconds,
        ids_enabled: idsEnabled,
        ids_threshold: idsThreshold,
        ids_auto_block: idsAutoBlock
      });
      setMessage("Defenses synchronized successfully!");
      if (onUpdate) onUpdate();
      setTimeout(() => setMessage(null), 3000);
    } catch (err: any) {
      setMessage("Failed to update defenses: " + err.message);
    } finally {
      setSaving(false);
    }
  };

  const handleReset = async () => {
    try {
      await resetDefenses();
      setMessage("Defense state and lockout cooldowns cleared.");
      await loadDefenses();
      if (onUpdate) onUpdate();
      setTimeout(() => setMessage(null), 3000);
    } catch (err: any) {
      setMessage("Reset failed: " + err.message);
    }
  };

  return (
    <div className="cyber-card p-6 border border-slate-800 rounded-xl space-y-6">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 pb-4 border-b border-slate-800">
        <div>
          <div className="flex items-center space-x-2">
            <Sliders className="w-5 h-5 text-cyan-400" />
            <h2 className="text-lg font-bold text-white tracking-tight">Active Defense Countermeasures</h2>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Toggle and configure security controls to simulate attack mitigation dynamics.
          </p>
        </div>

        <div className="flex items-center space-x-2 w-full sm:w-auto">
          <button
            onClick={handleReset}
            className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-mono text-slate-300 border border-slate-700 flex items-center space-x-1 transition-all"
            title="Clear lockout timers and rate limit records"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Reset Counters</span>
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className="px-4 py-1.5 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-xs font-bold text-white shadow-md shadow-cyan-500/20 flex items-center space-x-1.5 transition-all disabled:opacity-50"
          >
            <Zap className="w-3.5 h-3.5" />
            <span>{saving ? "Saving..." : "Apply Defenses"}</span>
          </button>
        </div>
      </div>

      {message && (
        <div className={`p-3 rounded-lg text-xs font-mono ${message.includes("failed") ? "bg-rose-950/60 text-rose-300 border border-rose-800" : "bg-emerald-950/60 text-emerald-300 border border-emerald-800"}`}>
          {message}
        </div>
      )}

      {/* 3 Defense Modules Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* 1. Rate Limiting */}
        <div className={`p-4 rounded-xl border transition-all ${rateLimiterEnabled ? "bg-slate-900/90 border-cyan-500/40 shadow-sm shadow-cyan-500/10" : "bg-slate-950/40 border-slate-800/80 opacity-75"}`}>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <ShieldCheck className={`w-5 h-5 ${rateLimiterEnabled ? "text-cyan-400" : "text-slate-500"}`} />
              <h3 className="text-sm font-semibold text-white">Rate Limiter</h3>
            </div>
            <button
              onClick={() => setRateLimiterEnabled(!rateLimiterEnabled)}
              className={`relative inline-flex h-5 w-10 items-center rounded-full transition-colors ${rateLimiterEnabled ? "bg-cyan-500" : "bg-slate-700"}`}
            >
              <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${rateLimiterEnabled ? "translate-x-5" : "translate-x-1"}`} />
            </button>
          </div>
          <p className="text-xs text-slate-400 mb-4">
            Blocks requests exceeding allowance per client IP within a sliding time window (HTTP 429).
          </p>

          <div className="space-y-3 font-mono text-xs">
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Max Attempts:</span>
                <span className="text-cyan-400 font-bold">{rateLimitMax} reqs</span>
              </div>
              <input
                type="range"
                min="1"
                max="20"
                value={rateLimitMax}
                disabled={!rateLimiterEnabled}
                onChange={(e) => setRateLimitMax(Number(e.target.value))}
                className="w-full accent-cyan-400 bg-slate-800 rounded-lg cursor-pointer"
              />
            </div>
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Window Duration:</span>
                <span className="text-cyan-400 font-bold">{rateLimitWindow}s</span>
              </div>
              <input
                type="range"
                min="10"
                max="180"
                step="5"
                value={rateLimitWindow}
                disabled={!rateLimiterEnabled}
                onChange={(e) => setRateLimitWindow(Number(e.target.value))}
                className="w-full accent-cyan-400 bg-slate-800 rounded-lg cursor-pointer"
              />
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-[11px] font-mono text-slate-400">
            <span>Blocked Hits:</span>
            <span className="text-cyan-400 font-bold">{blockedCounts.rl}</span>
          </div>
        </div>

        {/* 2. Account Lockout */}
        <div className={`p-4 rounded-xl border transition-all ${lockoutEnabled ? "bg-slate-900/90 border-emerald-500/40 shadow-sm shadow-emerald-500/10" : "bg-slate-950/40 border-slate-800/80 opacity-75"}`}>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <Shield className={`w-5 h-5 ${lockoutEnabled ? "text-emerald-400" : "text-slate-500"}`} />
              <h3 className="text-sm font-semibold text-white">Account Lockout</h3>
            </div>
            <button
              onClick={() => setLockoutEnabled(!lockoutEnabled)}
              className={`relative inline-flex h-5 w-10 items-center rounded-full transition-colors ${lockoutEnabled ? "bg-emerald-500" : "bg-slate-700"}`}
            >
              <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${lockoutEnabled ? "translate-x-5" : "translate-x-1"}`} />
            </button>
          </div>
          <p className="text-xs text-slate-400 mb-4">
            Locks target account after repeated failures; rejects subsequent attempts for cooldown (HTTP 423).
          </p>

          <div className="space-y-3 font-mono text-xs">
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Failed Threshold:</span>
                <span className="text-emerald-400 font-bold">{lockoutMaxFailures} failures</span>
              </div>
              <input
                type="range"
                min="1"
                max="10"
                value={lockoutMaxFailures}
                disabled={!lockoutEnabled}
                onChange={(e) => setLockoutMaxFailures(Number(e.target.value))}
                className="w-full accent-emerald-400 bg-slate-800 rounded-lg cursor-pointer"
              />
            </div>
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Lockout Time:</span>
                <span className="text-emerald-400 font-bold">{lockoutSeconds}s</span>
              </div>
              <input
                type="range"
                min="5"
                max="120"
                step="5"
                value={lockoutSeconds}
                disabled={!lockoutEnabled}
                onChange={(e) => setLockoutSeconds(Number(e.target.value))}
                className="w-full accent-emerald-400 bg-slate-800 rounded-lg cursor-pointer"
              />
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-[11px] font-mono text-slate-400">
            <span>Lockout Interceptions:</span>
            <span className="text-emerald-400 font-bold">{blockedCounts.lo}</span>
          </div>
        </div>

        {/* 3. IDS Anomaly Detection */}
        <div className={`p-4 rounded-xl border transition-all ${idsEnabled ? "bg-slate-900/90 border-rose-500/40 shadow-sm shadow-rose-500/10" : "bg-slate-950/40 border-slate-800/80 opacity-75"}`}>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <ShieldAlert className={`w-5 h-5 ${idsEnabled ? "text-rose-400" : "text-slate-500"}`} />
              <h3 className="text-sm font-semibold text-white">Intrusion Detection</h3>
            </div>
            <button
              onClick={() => setIdsEnabled(!idsEnabled)}
              className={`relative inline-flex h-5 w-10 items-center rounded-full transition-colors ${idsEnabled ? "bg-rose-500" : "bg-slate-700"}`}
            >
              <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${idsEnabled ? "translate-x-5" : "translate-x-1"}`} />
            </button>
          </div>
          <p className="text-xs text-slate-400 mb-4">
            Detects high-frequency brute force velocity and can automatically quarantine hostile IPs (HTTP 403).
          </p>

          <div className="space-y-3 font-mono text-xs">
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Alert Threshold:</span>
                <span className="text-rose-400 font-bold">{idsThreshold} attempts/30s</span>
              </div>
              <input
                type="range"
                min="2"
                max="15"
                value={idsThreshold}
                disabled={!idsEnabled}
                onChange={(e) => setIdsThreshold(Number(e.target.value))}
                className="w-full accent-rose-400 bg-slate-800 rounded-lg cursor-pointer"
              />
            </div>
            <div className="flex items-center justify-between pt-2">
              <span className="text-slate-300">Auto-Quarantine IP:</span>
              <button
                onClick={() => setIdsAutoBlock(!idsAutoBlock)}
                disabled={!idsEnabled}
                className={`text-[11px] px-2 py-0.5 rounded border font-mono ${idsAutoBlock ? "bg-rose-950 text-rose-300 border-rose-700" : "bg-slate-800 text-slate-400 border-slate-700"}`}
              >
                {idsAutoBlock ? "ACTIVE (BLOCK)" : "MONITOR ONLY"}
              </button>
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-800/80 flex items-center justify-between text-[11px] font-mono text-slate-400">
            <span>IDS Quarantines:</span>
            <span className="text-rose-400 font-bold">{blockedCounts.ids}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
