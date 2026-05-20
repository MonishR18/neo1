import { motion } from "framer-motion";
import {
  LayoutGrid, Users, GitBranch, Brain, Database, FileText,
  Terminal, Activity, Settings, Sparkles,
} from "lucide-react";
import { sidebarModules } from "@/lib/mock-data";
import { useState } from "react";

const iconMap = {
  grid: LayoutGrid, users: Users, git: GitBranch, brain: Brain,
  database: Database, file: FileText, terminal: Terminal,
  activity: Activity, settings: Settings,
};

export function Sidebar() {
  const [active, setActive] = useState("dashboard");
  return (
    <aside className="glass-strong w-64 flex flex-col p-4 gap-2 border-r border-border">
      <div className="flex items-center gap-3 px-2 py-4">
        <div className="relative">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-primary to-accent flex items-center justify-center glow-cyan">
            <Sparkles className="w-5 h-5 text-primary-foreground" />
          </div>
          <span className="absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-emerald border-2 border-background animate-pulse" />
        </div>
        <div>
          <div className="text-sm font-semibold tracking-tight">NEXUS</div>
          <div className="text-[10px] text-muted-foreground mono uppercase tracking-widest">AI Research OS</div>
        </div>
      </div>

      <nav className="flex flex-col gap-1 mt-2">
        {sidebarModules.map((m) => {
          const Icon = iconMap[m.icon as keyof typeof iconMap];
          const isActive = active === m.id;
          return (
            <motion.button
              key={m.id}
              onClick={() => setActive(m.id)}
              whileHover={{ x: 2 }}
              className={`relative flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                isActive ? "text-foreground" : "text-muted-foreground hover:text-foreground"
              }`}
            >
              {isActive && (
                <motion.div
                  layoutId="sidebar-active"
                  className="absolute inset-0 rounded-lg bg-gradient-to-r from-primary/15 to-accent/10 border border-primary/30"
                />
              )}
              <Icon className="w-4 h-4 relative z-10" />
              <span className="relative z-10 font-medium">{m.label}</span>
              {isActive && <div className="ml-auto w-1 h-1 rounded-full bg-primary relative z-10 glow-cyan" />}
            </motion.button>
          );
        })}
      </nav>

      <div className="mt-auto glass rounded-xl p-3">
        <div className="flex items-center justify-between text-[10px] mono text-muted-foreground uppercase tracking-wider mb-2">
          <span>System</span>
          <span className="text-emerald">● online</span>
        </div>
        <div className="space-y-1.5">
          <Bar label="GPU" value={68} color="cyan" />
          <Bar label="MEM" value={42} color="violet" />
          <Bar label="NET" value={87} color="emerald" />
        </div>
      </div>
    </aside>
  );
}

function Bar({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div className="flex items-center gap-2 text-[10px] mono">
      <span className="w-7 text-muted-foreground">{label}</span>
      <div className="flex-1 h-1 rounded-full bg-muted overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${value}%` }}
          transition={{ duration: 1.2, ease: "easeOut" }}
          className="h-full rounded-full"
          style={{ background: `var(--${color})` }}
        />
      </div>
      <span className="w-7 text-right text-foreground">{value}%</span>
    </div>
  );
}
