import "./globals.css";
import Link from "next/link";
import { Shield, Flame, Terminal, GitCompare, BarChart3, Key, FileText, Activity } from "lucide-react";

export const metadata = {
  title: "Dictionary Attack Emulator // Cyber Security Lab",
  description: "Next-gen simulation platform for dictionary attack analysis, defensive rate limiting, lockout policies, and IDS detection.",
};

const NAV_ITEMS = [
  { label: "Dashboard", href: "/", icon: Activity },
  { label: "Attack Launcher", href: "/attack", icon: Flame },
  { label: "Live Monitor", href: "/monitor", icon: Terminal },
  { label: "A/B Matrix Test", href: "/ab-test", icon: GitCompare },
  { label: "Analytics & Comparison", href: "/comparison", icon: BarChart3 },
  { label: "Offline Hash Lab", href: "/offline", icon: Key },
  { label: "Security Logs", href: "/logs", icon: FileText },
];

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="bg-[#070b14] text-slate-100 min-h-screen flex flex-col font-sans">
        {/* Cyber Top Navigation */}
        <header className="sticky top-0 z-50 border-b border-slate-800/80 bg-[#070b14]/90 backdrop-blur-md">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-between h-16">
              {/* Logo & Title */}
              <div className="flex items-center space-x-3">
                <div className="w-10 h-10 rounded-lg bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-400 shadow-sm shadow-cyan-500/20">
                  <Shield className="w-5 h-5 animate-pulse-slow" />
                </div>
                <div>
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-mono font-bold tracking-widest text-cyan-400 uppercase bg-cyan-950/60 px-1.5 py-0.5 rounded border border-cyan-800/40">
                      SEC-LAB v1.0
                    </span>
                    <div className="flex items-center space-x-1.5 text-xs text-emerald-400 font-mono">
                      <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping inline-block" />
                      <span>ONLINE</span>
                    </div>
                  </div>
                  <h1 className="text-base font-semibold tracking-tight text-white flex items-center space-x-1">
                    <span>Dictionary Attack</span>
                    <span className="text-cyan-400 font-mono">Emulator</span>
                  </h1>
                </div>
              </div>

              {/* Navigation Links */}
              <nav className="hidden lg:flex items-center space-x-1">
                {NAV_ITEMS.map((item) => {
                  const Icon = item.icon;
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className="px-3 py-2 rounded-md text-xs font-medium text-slate-300 hover:text-cyan-400 hover:bg-slate-800/50 transition-colors flex items-center space-x-1.5 border border-transparent hover:border-slate-700/60"
                    >
                      <Icon className="w-3.5 h-3.5 text-slate-400" />
                      <span>{item.label}</span>
                    </Link>
                  );
                })}
              </nav>

              {/* Quick Badge */}
              <div className="flex items-center space-x-3">
                <div className="hidden sm:flex items-center space-x-2 px-3 py-1 rounded-full bg-slate-900/80 border border-slate-700/70 text-xs font-mono text-slate-400">
                  <span className="text-slate-500">API:</span>
                  <span className="text-cyan-400">:8000</span>
                </div>
              </div>
            </div>

            {/* Mobile / Tablet Horizontal Nav Scroll */}
            <div className="lg:hidden flex space-x-2 py-2 overflow-x-auto border-t border-slate-800/60 scrollbar-none">
              {NAV_ITEMS.map((item) => {
                const Icon = item.icon;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className="px-3 py-1.5 rounded text-xs font-medium whitespace-nowrap bg-slate-900/70 text-slate-300 hover:text-cyan-400 border border-slate-800 flex items-center space-x-1.5"
                  >
                    <Icon className="w-3.5 h-3.5 text-slate-400" />
                    <span>{item.label}</span>
                  </Link>
                );
              })}
            </div>
          </div>
        </header>

        {/* Main Content Area */}
        <div className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </div>

        {/* Cyber Footer */}
        <footer className="border-t border-slate-800/60 bg-[#050811] py-4 text-xs font-mono text-slate-500">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-2">
            <div className="flex items-center space-x-2">
              <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
              <span>Computer Networks & Cybersecurity Defense Simulation Lab</span>
            </div>
            <div className="flex items-center space-x-4">
              <span>FastAPI Backend + Next.js 14 Engine</span>
              <span>•</span>
              <span className="text-slate-400">Target User: admin</span>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
