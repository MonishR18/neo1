import { memoryNodes } from "@/lib/mock-data";
import { motion } from "framer-motion";
import { Database } from "lucide-react";

const typeColor: Record<string, string> = {
  semantic: "cyan",
  episodic: "violet",
  factual: "emerald",
  procedural: "amber",
};

export function MemoryExplorer() {
  return (
    <div className="glass-strong rounded-2xl p-5">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold flex items-center gap-2">
            <Database className="w-4 h-4 text-primary" /> Memory Recall
          </h3>
          <p className="text-[10px] mono text-muted-foreground uppercase tracking-widest">vector index · 142k embeddings</p>
        </div>
        <button className="text-[10px] mono text-primary hover:underline">explore →</button>
      </div>

      <div className="space-y-2">
        {memoryNodes.map((m, i) => (
          <motion.div
            key={m.id}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className="flex items-center gap-3 p-2.5 rounded-lg glass hover:border-primary/30 transition-colors group cursor-pointer"
          >
            <div
              className="w-8 h-8 rounded-md flex items-center justify-center text-[10px] mono font-bold"
              style={{
                background: `color-mix(in oklab, var(--${typeColor[m.type]}) 20%, transparent)`,
                color: `var(--${typeColor[m.type]})`,
              }}
            >
              {m.type[0].toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-xs font-medium truncate">{m.label}</div>
              <div className="text-[10px] mono text-muted-foreground uppercase tracking-wider">{m.type}</div>
            </div>
            <div className="flex flex-col items-end gap-1">
              <span className="text-[10px] mono text-foreground/80">{m.weight.toFixed(2)}</span>
              <div className="w-16 h-1 rounded-full bg-muted overflow-hidden">
                <div
                  className="h-full rounded-full"
                  style={{ width: `${m.weight * 100}%`, background: `var(--${typeColor[m.type]})` }}
                />
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
