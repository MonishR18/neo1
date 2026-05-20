import { motion } from "framer-motion";
import { useMaaraContext } from "@/context/MaaraContext";

export function AgentRoster() {
  const { agents } = useMaaraContext();
  return (
    <div className="glass-strong rounded-2xl p-5">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold">Active Agents</h3>
          <p className="text-[10px] mono text-muted-foreground uppercase tracking-widest">5 deployed · 3 reasoning</p>
        </div>
      </div>
      <div className="space-y-2">
        {agents.map((a, i) => (
          <motion.div
            key={a.id}
            initial={{ opacity: 0, y: 5 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
            className="flex items-center gap-3 p-2.5 rounded-lg glass"
          >
            <div className="relative">
              <div
                className="w-9 h-9 rounded-full flex items-center justify-center text-[10px] font-bold border"
                style={{
                  background: `color-mix(in oklab, var(--${a.color}) 25%, var(--background))`,
                  borderColor: `var(--${a.color})`,
                  color: `var(--${a.color})`,
                }}
              >
                {a.name.slice(0, 2).toUpperCase()}
              </div>
              <span
                className="absolute -bottom-0.5 -right-0.5 w-2.5 h-2.5 rounded-full border-2 border-background"
                style={{ background: a.status === "idle" ? "var(--muted-foreground)" : `var(--${a.color})` }}
              />
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-xs font-medium">{a.name}</div>
              <div className="text-[10px] mono text-muted-foreground">{a.role}</div>
            </div>
            <div className="text-right">
              <div className="text-[10px] mono text-foreground/80">{a.tasks} tasks</div>
              <div className="text-[10px] mono text-muted-foreground">{(a.tokens / 1000).toFixed(1)}k tok</div>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
