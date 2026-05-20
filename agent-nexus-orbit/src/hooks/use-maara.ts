import { useCallback, useEffect, useState } from "react";
import { api, clearToken, setToken, type OrchestrationResult, type Workflow } from "@/lib/api";
import { agents as mockAgents, reasoningStream as mockReasoning } from "@/lib/mock-data";

export type ConnectionStatus = "connecting" | "connected" | "offline" | "mock";

export interface ReasoningItem {
  agent: string;
  time: string;
  type: string;
  text: string;
}

const AGENT_NAMES: Record<string, string> = {
  planner: "Planner",
  researcher: "Researcher",
  coding: "Executor",
  critic: "Critic",
  memory: "Memory",
  analyst: "Analyst",
  architect: "Architect",
  security: "Security",
  presentation: "Presentation",
};

export function useMaara() {
  const [status, setStatus] = useState<ConnectionStatus>("connecting");
  const [workflow, setWorkflow] = useState<Workflow | null>(null);
  const [orchestration, setOrchestration] = useState<OrchestrationResult | null>(null);
  const [reasoning, setReasoning] = useState<ReasoningItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const pushReasoning = useCallback((agent: string, type: string, text: string) => {
    const time = new Date().toISOString().slice(11, 23);
    setReasoning((prev) => [...prev.slice(-7), { agent, time, type, text }]);
  }, []);

  useEffect(() => {
    // Skip on SSR — avoids fetch/proxy during server render
    if (typeof window === "undefined") return;

    let cancelled = false;
    (async () => {
      try {
        await api.health();
        if (!cancelled) setStatus("connected");
      } catch {
        if (!cancelled) {
          setStatus("mock");
          setReasoning(mockReasoning.slice(0, 5).map((r) => ({ ...r })));
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const ensureAuth = useCallback(async () => {
    const demoEmail = "demo@nexus.ai";
    const demoPass = "demo123456";
    try {
      const tokens = await api.login(demoEmail, demoPass);
      setToken(tokens.access_token);
      return;
    } catch {
      await api.register(demoEmail, demoPass, "Nexus Demo");
      const tokens = await api.login(demoEmail, demoPass);
      setToken(tokens.access_token);
    }
  }, []);

  const startResearch = useCallback(
    async (goal: string) => {
      setLoading(true);
      setError(null);
      try {
        if (status === "mock") {
          setWorkflow({
            id: "mock-wf",
            name: "Demo Research",
            goal,
            status: "running",
            created_at: new Date().toISOString(),
          });
          mockReasoning.forEach((r, i) => {
            setTimeout(() => pushReasoning(r.agent, r.type, r.text), i * 800);
          });
          return;
        }

        await ensureAuth();
        const wf = await api.createWorkflow("Nexus Research", goal, "Started from NEXUS console");
        setWorkflow(wf);
        pushReasoning("Orchestrator", "decision", `Workflow created: ${wf.id.slice(0, 8)}…`);

        const result = await api.startWorkflow(wf.id, { source: "nexus-console" });
        setOrchestration(result);
        pushReasoning("Orchestrator", "decision", `Orchestration ${result.status} · ${result.correlation_id.slice(0, 8)}`);

        if (result.result?.pipeline) {
          const pipeline = result.result.pipeline as Record<string, { output?: string }>;
          for (const [role, data] of Object.entries(pipeline)) {
            const name = AGENT_NAMES[role] ?? role;
            pushReasoning(name, "stream", (data?.output ?? "").slice(0, 120) + "…");
          }
        }
      } catch (e) {
        setError(e instanceof Error ? e.message : "Orchestration failed");
        setStatus("offline");
      } finally {
        setLoading(false);
      }
    },
    [status, ensureAuth, pushReasoning],
  );

  const logout = useCallback(() => {
    clearToken();
    setWorkflow(null);
    setOrchestration(null);
  }, []);

  const liveAgents = mockAgents.map((a) => ({
    ...a,
    status: workflow?.status === "running" ? ("reasoning" as const) : a.status,
  }));

  return {
    status,
    workflow,
    orchestration,
    reasoning,
    error,
    loading,
    agents: liveAgents,
    startResearch,
    logout,
    pushReasoning,
  };
}
