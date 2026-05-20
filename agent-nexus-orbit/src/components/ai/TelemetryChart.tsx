import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis, CartesianGrid } from "recharts";
import { telemetryData } from "@/lib/mock-data";

export function TelemetryChart() {
  return (
    <div className="glass-strong rounded-2xl p-5 h-[280px] flex flex-col">
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="text-sm font-semibold">Orchestration Telemetry</h3>
          <p className="text-[10px] mono text-muted-foreground uppercase tracking-widest">tokens/sec · latency · concurrency</p>
        </div>
        <div className="flex gap-3 text-[10px] mono">
          <span className="flex items-center gap-1 text-muted-foreground"><span className="w-2 h-0.5 bg-cyan inline-block" />tokens</span>
          <span className="flex items-center gap-1 text-muted-foreground"><span className="w-2 h-0.5 bg-violet inline-block" />latency</span>
        </div>
      </div>
      <div className="flex-1">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={telemetryData}>
            <defs>
              <linearGradient id="g1" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="oklch(0.78 0.16 195)" stopOpacity={0.5} />
                <stop offset="100%" stopColor="oklch(0.78 0.16 195)" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="g2" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="oklch(0.65 0.22 290)" stopOpacity={0.4} />
                <stop offset="100%" stopColor="oklch(0.65 0.22 290)" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="oklch(1 0 0 / 0.05)" vertical={false} />
            <XAxis dataKey="t" stroke="oklch(0.7 0.03 250)" fontSize={10} axisLine={false} tickLine={false} />
            <YAxis stroke="oklch(0.7 0.03 250)" fontSize={10} axisLine={false} tickLine={false} />
            <Tooltip
              contentStyle={{
                background: "oklch(0.2 0.03 262)",
                border: "1px solid oklch(1 0 0 / 0.1)",
                borderRadius: 8,
                fontSize: 11,
              }}
            />
            <Area type="monotone" dataKey="tokens" stroke="oklch(0.78 0.16 195)" strokeWidth={2} fill="url(#g1)" />
            <Area type="monotone" dataKey="latency" stroke="oklch(0.65 0.22 290)" strokeWidth={2} fill="url(#g2)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
