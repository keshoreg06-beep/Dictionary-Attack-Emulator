"use client";

import React, { useState, useEffect } from "react";
import { Key, ShieldCheck, Zap, Hash, Copy, Check, ArrowRight, ShieldAlert, Cpu } from "lucide-react";
import { crackHashOffline, generateHash, getSampleHashes, runSaltComparison } from "@/services/api";

export default function OfflinePage() {
  const [targetHash, setTargetHash] = useState("5f4dcc3b5aa765d61d8327deb882cf99"); // MD5 of "password"
  const [algorithm, setAlgorithm] = useState("md5");
  const [salt, setSalt] = useState("");
  const [customWords, setCustomWords] = useState("");
  const [cracking, setCracking] = useState(false);
  const [crackResult, setCrackResult] = useState<any>(null);

  // Samples
  const [samples, setSamples] = useState<any[]>([]);

  // Generator
  const [plainInput, setPlainInput] = useState("letmein");
  const [genAlgo, setGenAlgo] = useState("sha256");
  const [genSalt, setGenSalt] = useState("");
  const [generatedResult, setGeneratedResult] = useState<any>(null);

  // Salt Demo
  const [saltDemoPassword, setSaltDemoPassword] = useState("letmein");
  const [saltDemoRunning, setSaltDemoRunning] = useState(false);
  const [saltDemoResult, setSaltDemoResult] = useState<any>(null);

  useEffect(() => {
    getSampleHashes().then((data) => {
      if (data && data.samples) setSamples(data.samples);
    }).catch(() => null);
  }, []);

  const handleCrack = async (e: React.FormEvent) => {
    e.preventDefault();
    setCracking(true);
    setCrackResult(null);
    try {
      const res = await crackHashOffline({
        target_hash: targetHash.trim(),
        algorithm,
        salt: salt || undefined,
        custom_words: customWords || undefined,
      });
      setCrackResult(res);
    } catch (err: any) {
      alert("Cracking failed: " + err.message);
    } finally {
      setCracking(false);
    }
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await generateHash(plainInput, genAlgo, genSalt || undefined);
      setGeneratedResult(res);
    } catch (e: any) {
      alert("Hash generation failed: " + e.message);
    }
  };

  const handleRunSaltDemo = async () => {
    setSaltDemoRunning(true);
    try {
      const res = await runSaltComparison(saltDemoPassword);
      setSaltDemoResult(res);
    } catch (e: any) {
      alert("Demo failed: " + e.message);
    } finally {
      setSaltDemoRunning(false);
    }
  };

  return (
    <main className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="cyber-card p-6 border border-slate-800 rounded-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-mono text-cyan-400 mb-1">
            <Key className="w-4 h-4 text-emerald-400" />
            <span>CRYPTOGRAPHIC LAB // OFFLINE CRACKING</span>
          </div>
          <h1 className="text-2xl font-bold text-white tracking-tight">
            Offline Hash Cracking & Salting Lab
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Simulate dictionary lookups against leaked password hashes without network throttling, and observe why cryptographic salting thwarts rainbow tables.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Section 1: Hash Cracker */}
        <div className="lg:col-span-2 cyber-card p-6 border border-slate-800 rounded-xl space-y-6">
          <div className="border-b border-slate-800 pb-3 flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Cpu className="w-5 h-5 text-cyan-400" />
              <h2 className="text-base font-bold text-white">Dictionary Hash Cracker</h2>
            </div>
            <span className="text-[11px] font-mono text-slate-500">Unrestricted CPU Compute</span>
          </div>

          {/* Preset Hash Chips */}
          {samples.length > 0 && (
            <div className="space-y-1.5">
              <span className="text-xs font-mono text-slate-400">Precomputed Sample Hashes:</span>
              <div className="flex flex-wrap gap-2">
                {samples.map((s, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => {
                      setTargetHash(s.hash);
                      setAlgorithm(s.algorithm);
                    }}
                    className="px-2.5 py-1 rounded bg-slate-900 hover:bg-slate-800 border border-slate-800 text-[11px] font-mono text-slate-300 transition-colors"
                  >
                    {s.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          <form onSubmit={handleCrack} className="space-y-4 font-mono text-xs">
            <div>
              <label className="block text-slate-300 mb-1">Target Hash String</label>
              <input
                type="text"
                value={targetHash}
                onChange={(e) => setTargetHash(e.target.value)}
                className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-cyan-300 font-mono focus:outline-none focus:border-cyan-500"
                placeholder="Paste hexadecimal hash..."
                required
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-slate-300 mb-1">Hashing Algorithm</label>
                <select
                  value={algorithm}
                  onChange={(e) => setAlgorithm(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-cyan-500"
                >
                  <option value="md5">MD5 (Insecure / Rapid)</option>
                  <option value="sha1">SHA-1 (Legacy)</option>
                  <option value="sha256">SHA-256 (Standard)</option>
                  <option value="sha512">SHA-512 (High Entropy)</option>
                  <option value="bcrypt">bcrypt (Slow / Work Factor)</option>
                </select>
              </div>

              <div>
                <label className="block text-slate-300 mb-1">Known Salt (Optional)</label>
                <input
                  type="text"
                  value={salt}
                  onChange={(e) => setSalt(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-cyan-500"
                  placeholder="Leave empty if unsalted"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={cracking}
              className="w-full py-2.5 rounded-lg bg-gradient-to-r from-emerald-500 to-cyan-600 hover:from-emerald-400 hover:to-cyan-500 text-white font-bold font-mono text-xs shadow-md shadow-emerald-500/20 flex items-center justify-center space-x-2 transition-all disabled:opacity-50"
            >
              <Zap className="w-4 h-4 fill-white" />
              <span>{cracking ? "Crunching Hashes..." : "EXECUTE OFFLINE CRACK"}</span>
            </button>
          </form>

          {/* Cracking Result Box */}
          {crackResult && (
            <div className={`p-4 rounded-xl border font-mono text-xs space-y-2 ${
              crackResult.found
                ? "bg-emerald-950/40 border-emerald-500 text-emerald-300"
                : "bg-rose-950/40 border-rose-800 text-rose-300"
            }`}>
              <div className="flex items-center justify-between">
                <span className="font-bold text-sm">
                  {crackResult.found ? "MATCH CONFIRMED! Plaintext Recovered" : "DICTIONARY EXHAUSTED: No Match Found"}
                </span>
                <span className="text-[11px] px-2 py-0.5 rounded bg-slate-900 border border-slate-800">
                  {crackResult.hashes_per_second.toLocaleString()} hashes/sec
                </span>
              </div>

              {crackResult.found && (
                <div className="p-2.5 rounded bg-slate-950 border border-emerald-600/60 text-white text-base font-bold flex items-center justify-between">
                  <span>Plaintext:</span>
                  <span className="text-emerald-400 tracking-wider">"{crackResult.cracked_password}"</span>
                </div>
              )}

              <div className="grid grid-cols-3 gap-2 pt-1 text-slate-400 text-[11px]">
                <div>Tested: <strong className="text-white">{crackResult.attempts}</strong></div>
                <div>Time: <strong className="text-white">{crackResult.duration_seconds}s</strong></div>
                <div>Algo: <strong className="text-white">{crackResult.algorithm.toUpperCase()}</strong></div>
              </div>
            </div>
          )}
        </div>

        {/* Section 2: Hash Generator */}
        <div className="cyber-card p-6 border border-slate-800 rounded-xl space-y-4">
          <div className="border-b border-slate-800 pb-3 flex items-center space-x-2 text-cyan-400">
            <Hash className="w-5 h-5" />
            <h3 className="text-base font-bold text-white">Hash Generator</h3>
          </div>
          <p className="text-xs text-slate-400">
            Generate digests of custom passwords to test offline cracking.
          </p>

          <form onSubmit={handleGenerate} className="space-y-3 font-mono text-xs">
            <div>
              <label className="block text-slate-400 mb-1">Plaintext Input:</label>
              <input
                type="text"
                value={plainInput}
                onChange={(e) => setPlainInput(e.target.value)}
                className="w-full px-3 py-1.5 bg-slate-900 border border-slate-700 rounded text-white focus:outline-none focus:border-cyan-500"
                required
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1">Algorithm:</label>
              <select
                value={genAlgo}
                onChange={(e) => setGenAlgo(e.target.value)}
                className="w-full px-3 py-1.5 bg-slate-900 border border-slate-700 rounded text-white focus:outline-none focus:border-cyan-500"
              >
                <option value="md5">MD5</option>
                <option value="sha1">SHA-1</option>
                <option value="sha256">SHA-256</option>
                <option value="sha512">SHA-512</option>
              </select>
            </div>

            <div>
              <label className="block text-slate-400 mb-1">Salt (Optional):</label>
              <input
                type="text"
                value={genSalt}
                onChange={(e) => setGenSalt(e.target.value)}
                className="w-full px-3 py-1.5 bg-slate-900 border border-slate-700 rounded text-white focus:outline-none focus:border-cyan-500"
                placeholder="e.g. s@lt123"
              />
            </div>

            <button
              type="submit"
              className="w-full py-2 rounded bg-slate-800 hover:bg-slate-700 text-cyan-300 font-bold border border-slate-700"
            >
              Generate Hash
            </button>
          </form>

          {generatedResult && (
            <div className="p-3 rounded-lg bg-slate-950 border border-cyan-800/60 font-mono text-xs space-y-1.5">
              <span className="text-slate-400 block text-[10px]">Computed Hash:</span>
              <div className="p-2 rounded bg-slate-900 text-cyan-300 break-all text-[11px] select-all">
                {generatedResult.hash}
              </div>
              <button
                onClick={() => {
                  setTargetHash(generatedResult.hash);
                  setAlgorithm(generatedResult.algorithm);
                  setSalt(generatedResult.salt || "");
                }}
                className="text-[11px] text-cyan-400 hover:underline flex items-center space-x-1 pt-1"
              >
                <span>Send to Cracker</span>
                <ArrowRight className="w-3 h-3" />
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Section 3: Salt Demonstration */}
      <div className="cyber-card p-6 border border-slate-800 rounded-xl space-y-6">
        <div className="border-b border-slate-800 pb-3 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2">
          <div>
            <div className="flex items-center space-x-2 text-rose-400">
              <ShieldAlert className="w-5 h-5" />
              <h2 className="text-lg font-bold text-white">
                Cryptographic Defense Lab: Salted vs Unsalted Hashes
              </h2>
            </div>
            <p className="text-xs text-slate-400 mt-1">
              Demonstrates why storing unsalted hashes allows instant dictionary matches, while a random per-user salt defeats precomputed rainbow tables and common dictionaries.
            </p>
          </div>

          <button
            onClick={handleRunSaltDemo}
            disabled={saltDemoRunning}
            className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-bold font-mono text-xs shadow-md flex items-center space-x-1.5 disabled:opacity-50"
          >
            <Zap className="w-3.5 h-3.5 fill-white" />
            <span>{saltDemoRunning ? "Running Test..." : "Run Salt Comparison"}</span>
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 font-mono text-xs">
          {/* Unsalted */}
          <div className="p-5 rounded-xl border border-rose-500/30 bg-rose-950/10 space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="font-bold text-rose-400 uppercase tracking-wider">
                1. Unsalted Hash (Vulnerable)
              </h4>
              <span className="text-[10px] px-2 py-0.5 rounded bg-rose-950 text-rose-300 border border-rose-800 font-bold">
                HIGH RISK
              </span>
            </div>
            <p className="text-slate-400 text-[11px]">
              Raw hash of "{saltDemoPassword}": identical across all users who choose this password. Attacker uses precomputed dictionary lookup.
            </p>
            {saltDemoResult && (
              <div className="p-3 rounded bg-slate-950/80 border border-slate-800 space-y-1.5">
                <div>Hash: <span className="text-slate-300 break-all text-[10px]">{saltDemoResult.unsalted.hash}</span></div>
                <div className="flex justify-between text-rose-300 font-bold pt-1">
                  <span>Cracked Status:</span>
                  <span>{saltDemoResult.unsalted.cracked ? "CRACKED INSTANTLY" : "Not in wordlist"}</span>
                </div>
                <div className="text-slate-500 text-[10px]">
                  Attempts: {saltDemoResult.unsalted.attempts} | Time: {saltDemoResult.unsalted.duration}s
                </div>
              </div>
            )}
          </div>

          {/* Salted */}
          <div className="p-5 rounded-xl border border-emerald-500/30 bg-emerald-950/10 space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="font-bold text-emerald-400 uppercase tracking-wider">
                2. Cryptographically Salted (Secure)
              </h4>
              <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 font-bold">
                PROTECTED
              </span>
            </div>
            <p className="text-slate-400 text-[11px]">
              Random salt prepended before hashing: changes the output digest completely. Standard wordlist lookups fail 100%.
            </p>
            {saltDemoResult && (
              <div className="p-3 rounded bg-slate-950/80 border border-slate-800 space-y-1.5">
                <div>Salt: <span className="text-cyan-300 font-bold">"{saltDemoResult.salted.salt}"</span></div>
                <div>Hash: <span className="text-slate-300 break-all text-[10px]">{saltDemoResult.salted.hash}</span></div>
                <div className="flex justify-between text-emerald-400 font-bold pt-1">
                  <span>Cracked Status:</span>
                  <span>{saltDemoResult.salted.cracked ? "Cracked" : "PROTECTED (FAILED LOOKUP)"}</span>
                </div>
                <p className="text-[10px] text-slate-400 pt-1 border-t border-slate-800">
                  {saltDemoResult.salted.mitigation_explanation}
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
