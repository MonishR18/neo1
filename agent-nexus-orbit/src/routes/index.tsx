import { createFileRoute } from "@tanstack/react-router";
import { Sidebar } from "@/components/ai/Sidebar";
import { TopBar } from "@/components/ai/TopBar";
import { MetricCard } from "@/components/ai/MetricCard";
import { AgentGraph } from "@/components/ai/AgentGraph";
import { WorkflowGraph } from "@/components/ai/WorkflowGraph";
import { ReasoningStream } from "@/components/ai/ReasoningStream";
import { TelemetryChart } from "@/components/ai/TelemetryChart";
import { MemoryExplorer } from "@/components/ai/MemoryExplorer";
import { AgentRoster } from "@/components/ai/AgentRoster";
import { ResearchLauncher } from "@/components/ai/ResearchLauncher";
import { Activity, Brain, Cpu, Network } from "lucide-react";
import { useMaaraContext } from "@/context/MaaraContext";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "NEXUS — Multi-Agent AI Research OS" },
      { name: "description", content: "Enterprise-grade orchestration console for autonomous AI agents, workflows, and semantic memory." },
    ],
  }),
  component: Index,
});

function Index() {
  const { status, workflow } = useMaaraContext();
  return (
    <div className="flex min-h-screen text-foreground">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <TopBar />
        <main className="flex-1 p-6 space-y-6 overflow-x-hidden">
          <div>
            <div className="flex items-center gap-2 text-[10px] mono text-muted-foreground uppercase tracking-widest mb-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald animate-pulse" />
              orchestration · realtime
            </div>
            <h1 className="text-3xl font-semibold tracking-tight">
              <span className="text-gradient">Autonomous Research</span> in motion.
            </h1>
            <p className="text-sm text-muted-foreground mt-1">
              {status === "connected"
                ? "Live backend · multi-agent pipeline ready"
                : "5 agents · demo mode until API gateway is running"}
              {workflow ? ` · ${workflow.name}` : ""}
            </p>
          </div>

          <ResearchLauncher />

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <MetricCard label="Active Workflows" value="3" delta="+2 today" icon={Network} color="cyan"
              spark={[2, 3, 2, 4, 3, 5, 4, 6, 5, 7]} />
            <MetricCard label="Reasoning Cycles" value="1,284" delta="+18.4%" icon={Brain} color="violet"
              spark={[10, 14, 12, 18, 16, 22, 19, 25, 27, 32]} />
            <MetricCard label="Avg Latency" value="187ms" delta="-12ms" icon={Activity} color="emerald"
              spark={[210, 205, 200, 198, 195, 190, 188, 190, 187, 187]} />
            <MetricCard label="Token Throughput" value="14.2k/s" delta="+3.1%" icon={Cpu} color="amber"
              spark={[8, 9, 11, 10, 13, 12, 14, 13, 15, 14]} />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2"><AgentGraph /></div>
            <ReasoningStream />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 space-y-6">
              <WorkflowGraph />
              <TelemetryChart />
            </div>
            <div className="space-y-6">
              <AgentRoster />
              <MemoryExplorer />
            </div>
          </div>

          <footer className="pt-4 pb-2 flex items-center justify-between text-[10px] mono text-muted-foreground uppercase tracking-widest">
            <span>NEXUS v0.1 · Multi-Agent Research OS</span>
            <span className="flex items-center gap-3">
              <span>region us-west-2</span>
              <span className="text-emerald">● all systems nominal</span>
            </span>
          </footer>
        </main>
      </div>
    </div>
  );
}
