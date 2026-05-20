import { motion } from "framer-motion";
import { workflowNodes, workflowEdges } from "@/lib/mock-data";

const statusColor: Record<string, string> = {
  done: "var(--emerald)",
  active: "var(--cyan)",
  pending: "var(--muted-foreground)",
};

export function WorkflowGraph() {
  const byId = Object.fromEntries(workflowNodes.map((n) => [n.id, n]));
  return (
    <div className="glass-strong rounded-2xl p-5 h-[360px] relative overflow-hidden">
      <div className="flex items-center justify-between mb-2">
        <div>
          <h3 className="text-sm font-semibold">Execution DAG</h3>
          <p className="text-[10px] mono text-muted-foreground uppercase tracking-widest">workflow-7a · 8 nodes · 10 edges</p>
        </div>
        <div className="flex items-center gap-3 text-[10px] mono">
          <Legend color="emerald" label="done" />
          <Legend color="cyan" label="active" />
          <Legend color="muted-foreground" label="pending" />
        </div>
      </div>

      <svg className="absolute inset-0 w-full h-full" viewBox="0 0 100 100" preserveAspectRatio="none">
        {workflowEdges.map(([a, b], i) => {
          const A = byId[a], B = byId[b];
          const active = A.status === "done" || A.status === "active";
          return (
            <g key={i}>
              <line
                x1={A.x} y1={A.y} x2={B.x} y2={B.y}
                stroke={active ? "var(--cyan)" : "var(--border)"}
                strokeWidth="0.2"
                strokeDasharray={active ? "0" : "1 1"}
                opacity={active ? 0.7 : 0.3}
              />
              {active && (
                <motion.circle
                  r="0.5" fill="var(--cyan)"
                  animate={{ cx: [A.x, B.x], cy: [A.y, B.y] }}
                  transition={{ duration: 1.8, repeat: Infinity, delay: i * 0.2 }}
                />
              )}
            </g>
          );
        })}
      </svg>

      {workflowNodes.map((n, i) => (
        <motion.div
          key={n.id}
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: i * 0.05 }}
          className="absolute -translate-x-1/2 -translate-y-1/2"
          style={{ left: `${n.x}%`, top: `${n.y}%` }}
        >
          <div
            className="px-2.5 py-1.5 rounded-lg glass border text-[10px] mono whitespace-nowrap"
            style={{
              borderColor: statusColor[n.status],
              boxShadow: n.status === "active" ? `0 0 16px -4px ${statusColor[n.status]}` : "none",
            }}
          >
            <span className="w-1.5 h-1.5 rounded-full inline-block mr-1.5 align-middle" style={{ background: statusColor[n.status] }} />
            {n.label}
          </div>
        </motion.div>
      ))}
    </div>
  );
}

function Legend({ color, label }: { color: string; label: string }) {
  return (
    <span className="flex items-center gap-1 text-muted-foreground">
      <span className="w-1.5 h-1.5 rounded-full" style={{ background: `var(--${color})` }} />
      {label}
    </span>
  );
}
