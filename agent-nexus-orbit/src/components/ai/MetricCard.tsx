import { motion } from "framer-motion";
import { type LucideIcon } from "lucide-react";

interface Props {
  label: string;
  value: string;
  delta: string;
  icon: LucideIcon;
  color?: "cyan" | "violet" | "emerald" | "amber" | "rose";
  spark?: number[];
}

export function MetricCard({ label, value, delta, icon: Icon, color = "cyan", spark = [] }: Props) {
  const positive = !delta.startsWith("-");
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-strong rounded-2xl p-5 relative overflow-hidden group hover:border-primary/30 transition-colors"
    >
      <div
        className="absolute -top-12 -right-12 w-32 h-32 rounded-full opacity-20 blur-2xl"
        style={{ background: `var(--${color})` }}
      />
      <div className="flex items-start justify-between mb-4 relative">
        <div>
          <div className="text-[10px] mono uppercase tracking-widest text-muted-foreground mb-1">{label}</div>
          <div className="text-2xl font-semibold tracking-tight">{value}</div>
        </div>
        <div
          className="w-9 h-9 rounded-lg flex items-center justify-center"
          style={{ background: `color-mix(in oklab, var(--${color}) 18%, transparent)`, color: `var(--${color})` }}
        >
          <Icon className="w-4 h-4" />
        </div>
      </div>
      <div className="flex items-end justify-between">
        <div className={`text-xs mono ${positive ? "text-emerald" : "text-rose"}`}>{delta}</div>
        {spark.length > 0 && <Spark data={spark} color={color} />}
      </div>
    </motion.div>
  );
}

function Spark({ data, color }: { data: number[]; color: string }) {
  const max = Math.max(...data), min = Math.min(...data);
  const w = 80, h = 24;
  const pts = data.map((v, i) => {
    const x = (i / (data.length - 1)) * w;
    const y = h - ((v - min) / (max - min || 1)) * h;
    return `${x},${y}`;
  }).join(" ");
  return (
    <svg width={w} height={h} className="overflow-visible">
      <polyline
        fill="none"
        stroke={`var(--${color})`}
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        points={pts}
      />
    </svg>
  );
}
