"use client";

import React, { useState, useEffect, useRef } from "react";
import { Terminal, Play, Square, Trash2, ArrowDown, ShieldAlert, CheckCircle2, AlertCircle } from "lucide-react";
import { getWsUrl, getAttackStatus, stopAttack } from "@/services/api";

interface AttackLogEvent {
  attempt: number;
  total: number;
  username: string;
  candidate_password: string;
  status: string;
  http_status: number;
  latency_ms: number;
  defense_trigger?: string;
  message: string;
  timestamp: number;
  rps?: number;
}

interface DefenseUpdateEvent {
  type: "DEFENSES_UPDATED";
  data: {
    timestamp: number;
    defenses: {
      rate_limiter: { enabled: boolean };
      account_lockout: { enabled: boolean };
      ids: { enabled: boolean };
    };
  };
}

interface AttackMonitorEvent {
  type: "ATTEMPT";
  data: AttackLogEvent;
}

type MonitorEvent = AttackMonitorEvent | DefenseUpdateEvent;

export default function AttackMonitor() {
  const [logs, setLogs] = useState<MonitorEvent[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [rps, setRps] = useState(0);
  const [autoScroll, setAutoScroll] = useState(true);
  const [lastSummary, setLastSummary] = useState<any>(null);
  const [connected, setConnected] = useState(false);

  const terminalRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const recentEventsSignatureRef = useRef<string | null>(null);
  const logsClearedRef = useRef(false);

  // Connect to WebSocket
  useEffect(() => {
    let ws: WebSocket | null = null;
    let pollInterval: any = null;

    const syncRecentEvents = (events: unknown) => {
      if (!Array.isArray(events)) return;

      const recentEvents = events.filter(
        (item): item is MonitorEvent =>
          item !== null &&
          typeof item === "object" &&
          "type" in item &&
          (item.type === "ATTEMPT" || item.type === "DEFENSES_UPDATED")
      );
      const signature = JSON.stringify(recentEvents);
      if (signature === recentEventsSignatureRef.current) return;

      const hadPreviousEvents = recentEventsSignatureRef.current !== null;
      recentEventsSignatureRef.current = signature;
      if (logsClearedRef.current) {
        if (!hadPreviousEvents) return;
        logsClearedRef.current = false;
      }

      setLogs(recentEvents);
    };

    const connectWs = () => {
      try {
        const url = getWsUrl();
        ws = new WebSocket(url);
        wsRef.current = ws;

        ws.onopen = () => {
          setConnected(true);
        };

        ws.onmessage = (event) => {
          try {
            const msg = JSON.parse(event.data);
            if (msg.type === "ATTEMPT") {
              const ev = msg.data;
              setIsRunning(true);
              if (ev.rps !== undefined) setRps(ev.rps);
              setLogs((prev) => [...prev.slice(-300), msg]);
            } else if (msg.type === "DEFENSES_UPDATED") {
              setLogs((prev) => [...prev.slice(-300), msg]);
            } else if (msg.type === "COMPLETED") {
              setIsRunning(false);
              setLastSummary(msg.data);
            } else if (msg.type === "INIT") {
              setIsRunning(msg.data?.is_running ?? false);
              if (msg.data?.last_summary) setLastSummary(msg.data.last_summary);
              syncRecentEvents(msg.data?.recent_events);
            }
          } catch (e) {
            console.error("WS message parse error:", e);
          }
        };

        ws.onerror = () => {
          setConnected(false);
        };

        ws.onclose = () => {
          setConnected(false);
          // Try to reconnect after 3 seconds
          setTimeout(connectWs, 3000);
        };
      } catch (err) {
        setConnected(false);
      }
    };

    connectWs();

    // Fallback polling if WebSocket fails
    pollInterval = setInterval(async () => {
      if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
        try {
          const st = await getAttackStatus();
          if (st) {
            setIsRunning(st.is_running);
            if (st.last_summary) setLastSummary(st.last_summary);
            syncRecentEvents(st.recent_events);
          }
        } catch (e) {}
      }
    }, 2000);

    return () => {
      if (ws) ws.close();
      if (pollInterval) clearInterval(pollInterval);
    };
  }, []);

  // Auto scroll
  useEffect(() => {
    if (autoScroll && terminalRef.current) {
      terminalRef.current.scrollTop = terminalRef.current.scrollHeight;
    }
  }, [logs, autoScroll]);

  const handleStop = async () => {
    await stopAttack();
    setIsRunning(false);
  };

  const handleClear = () => {
    logsClearedRef.current = true;
    setLogs([]);
    setLastSummary(null);
  };

  const getStatusBadge = (status: string, http: number) => {
    if (status === "SUCCESS" || http === 200) {
      return <span className="text-emerald-400 font-bold">[200 CRACKED]</span>;
    }
    if (status === "RATE_LIMITED" || http === 429) {
      return <span className="text-amber-400 font-bold">[429 RATE LIMITED]</span>;
    }
    if (status === "LOCKED_OUT" || http === 423) {
      return <span className="text-rose-400 font-bold">[423 LOCKED OUT]</span>;
    }
    if (status === "IDS_BLOCKED" || http === 403) {
      return <span className="text-purple-400 font-bold">[403 IDS BLOCKED]</span>;
    }
    return <span className="text-slate-500">[401 FAILED]</span>;
  };

  return (
    <div className="space-y-4">
      {/* Terminal Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 p-3.5 bg-slate-900/90 border border-slate-800 rounded-t-xl">
        <div className="flex items-center space-x-3">
          <div className="flex space-x-1.5">
            <span className="w-3 h-3 rounded-full bg-rose-500/80 inline-block"></span>
            <span className="w-3 h-3 rounded-full bg-amber-500/80 inline-block"></span>
            <span className="w-3 h-3 rounded-full bg-emerald-500/80 inline-block"></span>
          </div>
          <div className="h-4 w-[1px] bg-slate-800" />
          <div className="flex items-center space-x-2 text-xs font-mono">
            <Terminal className="w-4 h-4 text-cyan-400" />
            <span className="text-slate-300 font-medium">TTY // ATTACK EVENT BUS</span>
            <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${isRunning ? "bg-cyan-950 text-cyan-300 border border-cyan-700 animate-pulse" : "bg-slate-800 text-slate-400 border border-slate-700"}`}>
              {isRunning ? "STREAMING" : "STANDBY"}
            </span>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          {isRunning && (
            <div className="hidden sm:flex items-center space-x-2 text-xs font-mono text-cyan-400 bg-slate-950 px-2.5 py-1 rounded border border-cyan-800/60">
              <span>RATE:</span>
              <span className="font-bold">{rps} req/s</span>
            </div>
          )}

          {isRunning && (
            <button
              onClick={handleStop}
              className="px-3 py-1 bg-rose-950/80 hover:bg-rose-900 text-rose-300 border border-rose-800 text-xs font-mono rounded flex items-center space-x-1"
            >
              <Square className="w-3 h-3" />
              <span>Halt Attack</span>
            </button>
          )}

          <button
            onClick={() => setAutoScroll(!autoScroll)}
            className={`px-2.5 py-1 text-xs font-mono rounded border flex items-center space-x-1 ${autoScroll ? "bg-cyan-950/60 text-cyan-300 border-cyan-800" : "bg-slate-800 text-slate-400 border-slate-700"}`}
            title="Auto-scroll to latest event"
          >
            <ArrowDown className="w-3 h-3" />
            <span className="hidden sm:inline">Auto-Scroll</span>
          </button>

          <button
            onClick={handleClear}
            className="p-1 text-slate-400 hover:text-slate-200 rounded hover:bg-slate-800"
            title="Clear terminal stream"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Terminal Viewport */}
      <div
        ref={terminalRef}
        className="p-4 bg-[#050811] border-x border-b border-slate-800 rounded-b-xl font-mono text-xs h-[450px] overflow-y-auto space-y-1 select-text scroll-smooth"
      >
        <div className="text-slate-500 pb-2 border-b border-slate-900 flex justify-between">
          <span>Target Authentication Stream Initialized. Ready for injection.</span>
          <span>WebSocket: {connected ? "CONNECTED" : "POLLING"}</span>
        </div>

        {logs.length === 0 && (
          <div className="py-16 text-center text-slate-500 space-y-2">
            <p className="text-slate-400 font-bold">[SYSTEM IDLE]</p>
            <p className="text-xs">No active attack execution. Configure and launch an attack from the Attack Launcher.</p>
          </div>
        )}

        {logs.map((event, index) => {
          if (event.type === "DEFENSES_UPDATED") {
            const defenseStates = [
              `Rate Limiter ${event.data.defenses.rate_limiter.enabled ? "ON" : "OFF"}`,
              `Account Lockout ${event.data.defenses.account_lockout.enabled ? "ON" : "OFF"}`,
              `Intrusion Detection ${event.data.defenses.ids.enabled ? "ON" : "OFF"}`,
            ];

            return (
              <div
                key={`defenses-${index}`}
                className="py-1.5 px-2 rounded border border-cyan-800/60 bg-cyan-950/30 text-cyan-200 flex flex-wrap items-baseline gap-2"
              >
                <span className="text-slate-500 text-[10px]">
                  [{new Date(event.data.timestamp * 1000).toLocaleTimeString()}]
                </span>
                <span className="font-bold">[DEFENSES UPDATED]</span>
                <span className="text-slate-300">{defenseStates.join(" · ")}</span>
              </div>
            );
          }

          const log = event.data;
          const isSuccess = log.status === "SUCCESS" || log.http_status === 200;
          const isBlocked = ["RATE_LIMITED", "LOCKED_OUT", "IDS_BLOCKED"].includes(log.status);

          return (
            <div
              key={index}
              className={`py-1 px-2 rounded flex flex-wrap items-baseline gap-2 transition-colors ${
                isSuccess
                  ? "bg-emerald-950/60 border border-emerald-500/50 text-emerald-300"
                  : isBlocked
                  ? "bg-amber-950/40 border border-amber-800/40 text-amber-200"
                  : "hover:bg-slate-900/60 text-slate-300"
              }`}
            >
              <span className="text-slate-500 text-[10px]">
                [{new Date(log.timestamp * 1000).toLocaleTimeString()}]
              </span>
              <span className="text-cyan-400 font-bold">#{log.attempt}</span>
              {getStatusBadge(log.status, log.http_status)}
              <span className="text-slate-400">user:</span>
              <span className="text-white font-semibold">{log.username}</span>
              <span className="text-slate-400">pass:</span>
              <span className={isSuccess ? "text-emerald-300 font-extrabold bg-emerald-900/60 px-1 rounded" : "text-slate-400"}>
                "{log.candidate_password}"
              </span>
              <span className="text-slate-500 text-[11px]">({log.latency_ms}ms)</span>
              {log.defense_trigger && (
                <span className="text-[10px] px-1.5 py-0.2 rounded bg-slate-800 text-cyan-300 border border-slate-700">
                  ⚡ {log.defense_trigger}
                </span>
              )}
              {log.message && (
                <span className="text-slate-400 italic text-[11px]">— {log.message}</span>
              )}
            </div>
          );
        })}
      </div>

      {/* Summary Banner if Attack Completed */}
      {lastSummary && (
        <div className={`p-4 rounded-xl border flex flex-col md:flex-row items-start md:items-center justify-between gap-4 font-mono ${
          lastSummary.is_cracked
            ? "bg-emerald-950/50 border-emerald-600 text-emerald-300"
            : "bg-slate-900/80 border-cyan-800 text-slate-200"
        }`}>
          <div className="flex items-center space-x-3">
            {lastSummary.is_cracked ? (
              <CheckCircle2 className="w-8 h-8 text-emerald-400 shrink-0" />
            ) : (
              <ShieldAlert className="w-8 h-8 text-cyan-400 shrink-0" />
            )}
            <div>
              <h4 className="font-bold text-sm">
                {lastSummary.is_cracked
                  ? `INTRUSION SUCCESS: Credential Cracked!`
                  : `ATTACK CONCLUDED: All Candidates Exhausted`}
              </h4>
              <p className="text-xs text-slate-400 mt-0.5">
                {lastSummary.is_cracked ? (
                  <span>
                    Valid password for <strong>{lastSummary.username}</strong> is: <strong className="text-emerald-300 underline font-mono">"{lastSummary.cracked_password}"</strong>
                  </span>
                ) : (
                  <span>
                    Dictionary attack mitigated or exhausted without finding credentials. Total blocked: {lastSummary.total_blocked}
                  </span>
                )}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-4 text-xs font-mono">
            <div>
              <span className="text-slate-500 block">Total Reqs</span>
              <span className="font-bold text-white">{lastSummary.total_requests}</span>
            </div>
            <div>
              <span className="text-slate-500 block">Duration</span>
              <span className="font-bold text-white">{lastSummary.duration_seconds}s</span>
            </div>
            <div>
              <span className="text-slate-500 block">Blocked</span>
              <span className="font-bold text-amber-400">{lastSummary.total_blocked}</span>
            </div>
            <div>
              <span className="text-slate-500 block">Avg Speed</span>
              <span className="font-bold text-cyan-400">{lastSummary.attempts_per_second} req/s</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
