"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Flame, Target, Settings2, Sliders, Shield, Terminal, CheckCircle2, User, KeyRound } from "lucide-react";
import { startAttack, getWordlistInfo, updateTargetUser, getTargetUser } from "@/services/api";

export default function AttackConfigPage() {
  const router = useRouter();

  const [username, setUsername] = useState("admin");
  const [targetUrl, setTargetUrl] = useState("http://127.0.0.1:8000/api/auth/login");
  const [delayMs, setDelayMs] = useState(50);
  const [stopOnSuccess, setStopOnSuccess] = useState(true);
  const [useCustomWordlist, setUseCustomWordlist] = useState(false);
  const [customWords, setCustomWords] = useState("123456\npassword\nqwerty\nletmein\nadmin123\nsecret\nmonkey\nsunshine");
  
  const [wordlistStats, setWordlistStats] = useState<any>(null);
  const [launching, setLaunching] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  // Target password update
  const [newTargetPassword, setNewTargetPassword] = useState("letmein");
  const [passwordUpdatedMsg, setPasswordUpdatedMsg] = useState<string | null>(null);

  useEffect(() => {
    getWordlistInfo().then((info) => setWordlistStats(info)).catch(() => null);
  }, []);

  const handleLaunch = async (e: React.FormEvent) => {
    e.preventDefault();
    setLaunching(true);
    setStatusMsg(null);

    try {
      await startAttack({
        username,
        target_url: targetUrl,
        delay_ms: delayMs,
        stop_on_success: stopOnSuccess,
        custom_words: useCustomWordlist ? customWords : undefined,
      });

      setStatusMsg("Attack execution dispatched! Redirecting to Live Monitor...");
      setTimeout(() => {
        router.push("/monitor");
      }, 800);
    } catch (err: any) {
      setStatusMsg("Failed to launch attack: " + err.message);
      setLaunching(false);
    }
  };

  const handleUpdateTargetPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await updateTargetUser({ username, password: newTargetPassword });
      setPasswordUpdatedMsg(`Target user '${username}' password updated to: "${newTargetPassword}"`);
      setTimeout(() => setPasswordUpdatedMsg(null), 4000);
    } catch (e: any) {
      setPasswordUpdatedMsg("Error updating target credentials: " + e.message);
    }
  };

  return (
    <main className="space-y-6 max-w-5xl mx-auto">
      {/* Header */}
      <div className="cyber-card p-6 border border-slate-800 rounded-xl flex items-center justify-between">
        <div>
          <div className="flex items-center space-x-2 text-xs font-mono text-cyan-400 mb-1">
            <Flame className="w-4 h-4 text-rose-400" />
            <span>ATTACK VECTOR // CONFIGURATION ENGINE</span>
          </div>
          <h1 className="text-2xl font-bold text-white tracking-tight">
            Dictionary Attack Launcher
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Configure dictionary injection parameters, delay profiling, target endpoints, and credential testbeds.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Config Form */}
        <div className="lg:col-span-2 cyber-card p-6 border border-slate-800 rounded-xl space-y-6">
          <form onSubmit={handleLaunch} className="space-y-5">
            {/* Target Settings */}
            <div className="space-y-4">
              <h3 className="text-sm font-bold text-white flex items-center space-x-2 border-b border-slate-800 pb-2">
                <Target className="w-4 h-4 text-cyan-400" />
                <span>Target Specification</span>
              </h3>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 font-mono text-xs">
                <div>
                  <label className="block text-slate-300 mb-1">Target Username</label>
                  <input
                    type="text"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-cyan-500"
                    required
                  />
                </div>
                <div>
                  <label className="block text-slate-300 mb-1">Authentication Endpoint URL</label>
                  <input
                    type="text"
                    value={targetUrl}
                    onChange={(e) => setTargetUrl(e.target.value)}
                    className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-cyan-500"
                    required
                  />
                </div>
              </div>
            </div>

            {/* Wordlist Selector */}
            <div className="space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                <h3 className="text-sm font-bold text-white flex items-center space-x-2">
                  <Sliders className="w-4 h-4 text-cyan-400" />
                  <span>Dictionary & Wordlist Source</span>
                </h3>
                <div className="flex items-center space-x-2 text-xs font-mono">
                  <button
                    type="button"
                    onClick={() => setUseCustomWordlist(false)}
                    className={`px-2.5 py-1 rounded border ${!useCustomWordlist ? "bg-cyan-950 text-cyan-300 border-cyan-700" : "bg-slate-900 text-slate-400 border-slate-800"}`}
                  >
                    Built-in Common
                  </button>
                  <button
                    type="button"
                    onClick={() => setUseCustomWordlist(true)}
                    className={`px-2.5 py-1 rounded border ${useCustomWordlist ? "bg-cyan-950 text-cyan-300 border-cyan-700" : "bg-slate-900 text-slate-400 border-slate-800"}`}
                  >
                    Custom Wordlist
                  </button>
                </div>
              </div>

              {!useCustomWordlist ? (
                <div className="p-4 rounded-lg bg-slate-950/80 border border-slate-800 font-mono text-xs space-y-2">
                  <div className="flex justify-between text-slate-300">
                    <span>Default Corpus:</span>
                    <span className="text-cyan-400 font-bold">
                      {wordlistStats?.total_words ?? 50} candidate passwords
                    </span>
                  </div>
                  <div className="text-slate-500 text-[11px] truncate">
                    Sample: {wordlistStats?.sample?.slice(0, 7).join(", ")}...
                  </div>
                  <p className="text-[11px] text-slate-400 pt-1">
                    Contains top high-frequency passwords, common defaults, and test credentials.
                  </p>
                </div>
              ) : (
                <div className="space-y-2">
                  <label className="block text-xs font-mono text-slate-300">
                    Custom Candidates (one per line or comma-separated)
                  </label>
                  <textarea
                    rows={4}
                    value={customWords}
                    onChange={(e) => setCustomWords(e.target.value)}
                    className="w-full p-3 bg-slate-950 border border-slate-700 rounded-lg text-xs font-mono text-cyan-300 focus:outline-none focus:border-cyan-500"
                    placeholder="password1\npassword2\npassword3"
                  />
                </div>
              )}
            </div>

            {/* Attack Profile & Timing */}
            <div className="space-y-4 font-mono text-xs">
              <h3 className="text-sm font-bold text-white flex items-center space-x-2 border-b border-slate-800 pb-2">
                <Settings2 className="w-4 h-4 text-cyan-400" />
                <span>Execution Dynamics & Stealth Profile</span>
              </h3>

              <div>
                <div className="flex justify-between text-slate-300 mb-1.5">
                  <span>Inter-Request Delay (Latency):</span>
                  <span className="text-cyan-400 font-bold">
                    {delayMs === 0 ? "0ms (Rapid Burst / Flood)" : `${delayMs}ms (${delayMs < 100 ? "Fast" : delayMs < 300 ? "Balanced" : "Stealthy Drip"})`}
                  </span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="1000"
                  step="25"
                  value={delayMs}
                  onChange={(e) => setDelayMs(Number(e.target.value))}
                  className="w-full accent-cyan-400 bg-slate-800 rounded-lg cursor-pointer"
                />
                <div className="flex justify-between text-[10px] text-slate-500 mt-1">
                  <span>0ms (Burst)</span>
                  <span>250ms</span>
                  <span>500ms</span>
                  <span>1000ms (Stealth Drip)</span>
                </div>
              </div>

              <div className="flex items-center justify-between pt-2">
                <div>
                  <span className="text-white font-semibold block">Stop Immediately on Match</span>
                  <span className="text-[11px] text-slate-400">
                    Halt attack execution as soon as HTTP 200 SUCCESS is achieved.
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => setStopOnSuccess(!stopOnSuccess)}
                  className={`relative inline-flex h-5 w-10 items-center rounded-full transition-colors ${stopOnSuccess ? "bg-cyan-500" : "bg-slate-700"}`}
                >
                  <span className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${stopOnSuccess ? "translate-x-5" : "translate-x-1"}`} />
                </button>
              </div>
            </div>

            {statusMsg && (
              <div className={`p-3 rounded-lg text-xs font-mono ${statusMsg.includes("Failed") ? "bg-rose-950/60 text-rose-300 border border-rose-800" : "bg-cyan-950/60 text-cyan-300 border border-cyan-800"}`}>
                {statusMsg}
              </div>
            )}

            <button
              type="submit"
              disabled={launching}
              className="w-full py-3 rounded-xl bg-gradient-to-r from-rose-500 via-red-600 to-amber-600 hover:from-rose-400 hover:to-amber-500 text-white font-bold font-mono text-sm shadow-lg shadow-rose-500/20 flex items-center justify-center space-x-2 transition-all disabled:opacity-50"
            >
              <Flame className="w-4 h-4 fill-white" />
              <span>{launching ? "Initiating Attack Simulation..." : "LAUNCH DICTIONARY ATTACK"}</span>
            </button>
          </form>
        </div>

        {/* Target Credentials Switchboard */}
        <div className="space-y-6">
          <div className="cyber-card p-5 border border-slate-800 rounded-xl space-y-4">
            <div className="flex items-center space-x-2 text-cyan-400">
              <KeyRound className="w-5 h-5" />
              <h3 className="text-sm font-bold text-white">Target Account Setup</h3>
            </div>
            <p className="text-xs text-slate-400">
              Change the target credentials stored in the backend database to test cracking specific passwords.
            </p>

            <form onSubmit={handleUpdateTargetPassword} className="space-y-3 font-mono text-xs">
              <div>
                <label className="block text-slate-400 mb-1">Target Account:</label>
                <input
                  type="text"
                  value={username}
                  disabled
                  className="w-full px-3 py-1.5 bg-slate-900 border border-slate-800 rounded text-slate-400"
                />
              </div>
              <div>
                <label className="block text-slate-400 mb-1">Set Backend Password:</label>
                <input
                  type="text"
                  value={newTargetPassword}
                  onChange={(e) => setNewTargetPassword(e.target.value)}
                  className="w-full px-3 py-1.5 bg-slate-900 border border-slate-700 rounded text-white focus:outline-none focus:border-cyan-500"
                  placeholder="e.g. letmein or password"
                  required
                />
              </div>

              {passwordUpdatedMsg && (
                <div className="p-2 rounded bg-emerald-950/60 border border-emerald-800 text-emerald-300 text-[11px]">
                  {passwordUpdatedMsg}
                </div>
              )}

              <button
                type="submit"
                className="w-full py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 font-bold"
              >
                Update Secret in DB
              </button>
            </form>
          </div>

          <div className="cyber-card p-5 border border-slate-800 rounded-xl space-y-3 font-mono text-xs">
            <h4 className="font-bold text-white flex items-center space-x-2">
              <Shield className="w-4 h-4 text-cyan-400" />
              <span>Testing Guidelines</span>
            </h4>
            <ul className="space-y-2 text-slate-400 text-[11px] list-disc pl-4">
              <li>
                <strong>Baseline Test:</strong> Disable all defenses on the dashboard, run with 0ms delay. Crack success occurs rapidly!
              </li>
              <li>
                <strong>Rate Limiter Test:</strong> Enable Rate Limiter (5 req / 60s). Fast bursts are instantly blocked with 429.
              </li>
              <li>
                <strong>Lockout Test:</strong> Enable Lockout (3 failures). After 3 attempts, target is locked with 423.
              </li>
            </ul>
          </div>
        </div>
      </div>
    </main>
  );
}
