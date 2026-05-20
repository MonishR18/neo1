import { Command, Search, Bell, Zap } from "lucide-react";
import { motion } from "framer-motion";
import { useMaaraContext } from "@/context/MaaraContext";

export function TopBar() {
  const { status, workflow } = useMaaraContext();
  return (
    <header className="glass border-b border-border h-14 flex items-center px-6 gap-4 sticky top-0 z-30">
      <div className="flex items-center gap-2">
        <div className="text-xs mono text-muted-foreground uppercase tracking-widest">Workspace</div>
        <span className="text-muted-foreground/40">/</span>
        <div className="text-sm font-medium">Research Console</div>
        <span className="text-muted-foreground/40">/</span>
        <div className="text-sm text-primary">
          {workflow ? `wf-${workflow.id.slice(0, 8)}` : "session-a14f"}
        </div>
      </div>

      <div className="flex-1 max-w-xl mx-auto">
        <div className="relative group">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <input
            placeholder="Search agents, workflows, memory…"
            className="w-full glass rounded-lg pl-10 pr-20 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:border-primary/50 transition-colors"
          />
          <kbd className="absolute right-2.5 top-1/2 -translate-y-1/2 flex items-center gap-1 text-[10px] mono px-1.5 py-0.5 rounded border border-border bg-muted/50 text-muted-foreground">
            <Command className="w-2.5 h-2.5" /> K
          </kbd>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <motion.div
          animate={{ opacity: [0.6, 1, 0.6] }}
          transition={{ duration: 2, repeat: Infinity }}
          className="flex items-center gap-1.5 px-2.5 py-1 rounded-md glass mono text-[10px] uppercase tracking-wider"
        >
          <Zap className="w-3 h-3 text-amber" />
          <span className="text-muted-foreground">stream</span>
          <span className={status === "connected" ? "text-emerald" : "text-amber"}>
            {status === "connected" ? "live" : status}
          </span>
        </motion.div>
        <button className="relative p-2 rounded-lg glass hover:border-primary/30 transition-colors">
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 rounded-full bg-rose" />
        </button>
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent to-primary flex items-center justify-center text-xs font-semibold text-primary-foreground">
          AK
        </div>
      </div>
    </header>
  );
}
