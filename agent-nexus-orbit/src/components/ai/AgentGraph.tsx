import { motion } from "framer-motion";
import { agents, type Agent } from "@/lib/mock-data";

const connections: [string, string][] = [
  ["orchestrator", "researcher"],
  ["orchestrator", "analyst"],
  ["orchestrator", "critic"],
  ["orchestrator", "executor"],
  ["researcher", "analyst"],
  ["analyst", "critic"],
  ["executor", "analyst"],
];

export function AgentGraph() {
  const byId = Object.fromEntries(agents.map((a) => [a.id, a]));
  return (
    <div className="glass-strong rounded-2xl p-5 relative overflow-hidden h-[420px]">
      <div className="flex items-center justify-between mb-2 relative z-10">
        <div>
          <h3 className="text-sm font-semibold">Multi-Agent Network</h3>
          <p className="text-[10px] mono text-muted-foreground uppercase tracking-widest">Live inter-agent communication</p>
        </div>
        <div className="flex items-center gap-1.5 text-[10px] mono text-muted-foreground">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald animate-pulse" /> 5 agents · 7 channels
        </div>
      </div>

      <div className="absolute inset-0 grid-bg opacity-40" />

      <svg className="absolute inset-0 w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
        <defs>
          <linearGradient id="edge" x1="0" x2="1">
            <stop offset="0%" stopColor="var(--cyan)" stopOpacity="0.6" />
            <stop offset="100%" stopColor="var(--violet)" stopOpacity="0.6" />
          </linearGradient>
        </defs>
        {connections.map(([a, b], i) => {
          const A = byId[a], B = byId[b];
          return (
            <g key={i}>
              <line x1={A.x} y1={A.y} x2={B.x} y2={B.y} stroke="url(#edge)" strokeWidth="0.15" opacity="0.5" />
              <motion.circle
                r="0.4"
                fill="var(--cyan)"
                initial={{ offsetDistance: "0%" }}
                animate={{ cx: [A.x, B.x], cy: [A.y, B.y] }}
                transition={{ duration: 2 + (i % 3), repeat: Infinity, ease: "easeInOut", delay: i * 0.3 }}
              />
            </g>
          );
        })}
      </svg>

      {agents.map((a) => (
        <AgentNode key={a.id} agent={a} />
      ))}
    </div>
  );
}

function AgentNode({ agent }: { agent: Agent }) {
  const active = agent.status === "active" || agent.status === "reasoning";
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.6 }}
      animate={{ opacity: 1, scale: 1 }}
      className="absolute -translate-x-1/2 -translate-y-1/2 group"
      style={{ left: `${agent.x}%`, top: `${agent.y}%` }}
    >
      <div className="relative">
        {active && (
          <span
            className="absolute inset-0 rounded-full"
            style={{
              background: `var(--${agent.color})`,
              animation: "pulse-ring 2s ease-out infinite",
            }}
          />
        )}
        <div
          className="relative w-14 h-14 rounded-full flex items-center justify-center text-xs font-semibold border-2"
          style={{
            background: `color-mix(in oklab, var(--${agent.color}) 25%, var(--background))`,
            borderColor: `var(--${agent.color})`,
            color: `var(--${agent.color})`,
            boxShadow: `0 0 24px -4px var(--${agent.color})`,
          }}
        >
          {agent.name.slice(0, 2).toUpperCase()}
        </div>
      </div>
      <div className="absolute top-full mt-2 left-1/2 -translate-x-1/2 text-center whitespace-nowrap">
        <div className="text-[11px] font-medium">{agent.name}</div>
        <div className="text-[9px] mono text-muted-foreground uppercase">{agent.status} · {agent.latency}ms</div>
      </div>
    </motion.div>
  );
}
