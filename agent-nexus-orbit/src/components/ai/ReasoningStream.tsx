import { motion, AnimatePresence } from "framer-motion";
import { reasoningStream as mockReasoning } from "@/lib/mock-data";
import { useEffect, useState } from "react";
import { useMaaraContext } from "@/context/MaaraContext";

const typeColor: Record<string, string> = {
  decision: "cyan",
  tool: "amber",
  memory: "violet",
  thought: "emerald",
  stream: "cyan",
  reflection: "rose",
};

export function ReasoningStream() {
  const { reasoning, status } = useMaaraContext();
  const [items, setItems] = useState(mockReasoning.slice(0, 3));

  useEffect(() => {
    if (reasoning.length > 0) {
      setItems(reasoning);
      return;
    }
    if (status !== "mock") return;
    let i = 3;
    const id = setInterval(() => {
      setItems((prev) => {
        const next = [...prev, mockReasoning[i % mockReasoning.length]];
        return next.slice(-8);
      });
      i++;
    }, 2200);
    return () => clearInterval(id);
  }, [reasoning, status]);

  return (
    <div className="glass-strong rounded-2xl p-5 h-[420px] flex flex-col">
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="text-sm font-semibold flex items-center gap-2">
            Live Reasoning Stream
            <span className="w-1.5 h-1.5 rounded-full bg-emerald animate-pulse" />
          </h3>
          <p className="text-[10px] mono text-muted-foreground uppercase tracking-widest">streaming · ws://nexus.live</p>
        </div>
      </div>

      <div className="flex-1 overflow-hidden relative">
        <div className="absolute left-2 top-0 bottom-0 w-px bg-gradient-to-b from-transparent via-border to-transparent" />
        <AnimatePresence initial={false}>
          {items.map((it, idx) => (
            <motion.div
              key={`${it.time}-${idx}`}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0 }}
              className="relative pl-6 py-2"
            >
              <div
                className="absolute left-1.5 top-3.5 w-2 h-2 rounded-full ring-2 ring-background"
                style={{ background: `var(--${typeColor[it.type]})` }}
              />
              <div className="flex items-center gap-2 mb-0.5">
                <span className="text-[11px] font-semibold" style={{ color: `var(--${typeColor[it.type]})` }}>
                  {it.agent}
                </span>
                <span className="text-[9px] mono text-muted-foreground uppercase tracking-wider px-1.5 py-0.5 rounded border border-border">
                  {it.type}
                </span>
                <span className="text-[9px] mono text-muted-foreground ml-auto">{it.time}</span>
              </div>
              <div className="text-xs text-foreground/85 leading-relaxed mono">{it.text}</div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </div>
  );
}
