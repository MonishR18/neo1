import { useState } from "react";
import { Play, Loader2, AlertCircle, Wifi, WifiOff } from "lucide-react";
import { useMaaraContext } from "@/context/MaaraContext";

export function ResearchLauncher() {
  const { status, loading, error, workflow, startResearch } = useMaaraContext();
  const [goal, setGoal] = useState(
    "Analyze enterprise multi-agent AI orchestration trends and produce an executive brief.",
  );

  const statusLabel =
    status === "connected"
      ? { icon: Wifi, text: "API connected", class: "text-emerald" }
      : status === "mock"
        ? { icon: WifiOff, text: "Offline · demo mode", class: "text-amber" }
        : status === "connecting"
          ? { icon: Loader2, text: "Connecting…", class: "text-muted-foreground animate-spin" }
          : { icon: AlertCircle, text: "API offline", class: "text-rose" };

  const StatusIcon = statusLabel.icon;

  return (
    <div className="glass-strong rounded-2xl p-5 border border-primary/20">
      <div className="flex items-center justify-between mb-3">
        <div>
          <h3 className="text-sm font-semibold">Launch Research Workflow</h3>
          <p className="text-[10px] mono text-muted-foreground uppercase tracking-widest mt-0.5">
            orchestrator · 9 agents · reflection loop
          </p>
        </div>
        <div className={`flex items-center gap-1.5 text-[10px] mono uppercase ${statusLabel.class}`}>
          <StatusIcon className="w-3 h-3" />
          {statusLabel.text}
        </div>
      </div>

      <textarea
        value={goal}
        onChange={(e) => setGoal(e.target.value)}
        rows={2}
        className="w-full glass rounded-lg px-3 py-2 text-sm mb-3 resize-none focus:outline-none focus:border-primary/50"
        placeholder="Enter research goal…"
      />

      {error && (
        <p className="text-xs text-rose mb-2 flex items-center gap-1">
          <AlertCircle className="w-3 h-3" /> {error}
        </p>
      )}

      {workflow && (
        <p className="text-[10px] mono text-muted-foreground mb-2">
          workflow · {workflow.id.slice(0, 8)} · {workflow.status}
        </p>
      )}

      <button
        onClick={() => startResearch(goal)}
        disabled={loading || !goal.trim()}
        className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 disabled:opacity-50 transition-colors"
      >
        {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
        {loading ? "Orchestrating…" : "Start orchestration"}
      </button>
    </div>
  );
}
