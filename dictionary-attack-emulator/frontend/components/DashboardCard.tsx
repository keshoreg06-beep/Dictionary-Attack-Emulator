import React from "react";
import { LucideIcon } from "lucide-react";

interface DashboardCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: LucideIcon;
  trend?: string;
  badge?: string;
  glowColor?: "cyan" | "emerald" | "rose" | "amber";
}

export default function DashboardCard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  badge,
  glowColor = "cyan",
}: DashboardCardProps) {
  const glowStyles = {
    cyan: "border-cyan-500/20 hover:border-cyan-500/40 text-cyan-400 bg-cyan-500/5",
    emerald: "border-emerald-500/20 hover:border-emerald-500/40 text-emerald-400 bg-emerald-500/5",
    rose: "border-rose-500/20 hover:border-rose-500/40 text-rose-400 bg-rose-500/5",
    amber: "border-amber-500/20 hover:border-amber-500/40 text-amber-400 bg-amber-500/5",
  };

  const accentText = {
    cyan: "text-cyan-400",
    emerald: "text-emerald-400",
    rose: "text-rose-400",
    amber: "text-amber-400",
  }[glowColor];

  return (
    <div className={`p-5 rounded-xl border bg-gradient-to-br from-slate-900/90 to-slate-950/80 backdrop-blur-md shadow-lg transition-all duration-200 hover:-translate-y-0.5 ${glowStyles[glowColor]}`}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-mono uppercase tracking-wider text-slate-400">
          {title}
        </span>
        {Icon && (
          <div className={`p-2 rounded-lg bg-slate-800/80 border border-slate-700/60 ${accentText}`}>
            <Icon className="w-4 h-4" />
          </div>
        )}
      </div>

      <div className="mt-3 flex items-baseline justify-between">
        <p className="text-3xl font-bold font-mono tracking-tight text-white">
          {value}
        </p>
        {badge && (
          <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700">
            {badge}
          </span>
        )}
      </div>

      {(subtitle || trend) && (
        <div className="mt-2 flex items-center justify-between text-xs text-slate-400 font-mono">
          <span>{subtitle}</span>
          {trend && <span className={accentText}>{trend}</span>}
        </div>
      )}
    </div>
  );
}
