export type AgentStatus = "active" | "idle" | "reasoning" | "error";

export interface Agent {
  id: string;
  name: string;
  role: string;
  status: AgentStatus;
  model: string;
  latency: number;
  tasks: number;
  tokens: number;
  color: "cyan" | "violet" | "emerald" | "amber" | "rose";
  x: number;
  y: number;
}

export const agents: Agent[] = [
  { id: "orchestrator", name: "Orchestrator", role: "Lead Coordinator", status: "active", model: "gpt-4o", latency: 142, tasks: 12, tokens: 184320, color: "cyan", x: 50, y: 50 },
  { id: "researcher", name: "Researcher", role: "Web & Knowledge", status: "reasoning", model: "claude-opus", latency: 312, tasks: 4, tokens: 92140, color: "violet", x: 20, y: 25 },
  { id: "analyst", name: "Analyst", role: "Synthesis & Reasoning", status: "active", model: "gpt-4o", latency: 198, tasks: 3, tokens: 67200, color: "emerald", x: 82, y: 28 },
  { id: "critic", name: "Critic", role: "Reflection & QA", status: "idle", model: "claude-sonnet", latency: 88, tasks: 1, tokens: 31400, color: "amber", x: 18, y: 78 },
  { id: "executor", name: "Executor", role: "Tool & Code Runner", status: "active", model: "gpt-4o-mini", latency: 64, tasks: 7, tokens: 48900, color: "rose", x: 84, y: 76 },
];

export const reasoningStream = [
  { agent: "Orchestrator", time: "12:04:21.142", type: "decision", text: "Decomposing query into 4 parallel sub-tasks. Dispatching to Researcher and Analyst." },
  { agent: "Researcher", time: "12:04:21.480", type: "tool", text: "→ web_search('quantum error correction 2025 benchmarks')" },
  { agent: "Researcher", time: "12:04:22.018", type: "memory", text: "Retrieved 7 episodic memories from session-a14f (relevance ≥ 0.82)" },
  { agent: "Analyst", time: "12:04:22.341", type: "thought", text: "Hypothesis: surface-code thresholds correlate with qubit connectivity topology. Need data on heavy-hex vs. square lattice." },
  { agent: "Researcher", time: "12:04:22.870", type: "stream", text: "Streaming partial response… ‘IBM Heron r2 reports 0.36% physical error rate…’" },
  { agent: "Critic", time: "12:04:23.402", type: "reflection", text: "⚠ Claim lacks citation. Requesting source verification before synthesis." },
  { agent: "Executor", time: "12:04:23.711", type: "tool", text: "→ run_python('plot_threshold_curve(data)')" },
  { agent: "Orchestrator", time: "12:04:24.090", type: "decision", text: "Merging outputs. Confidence 0.91. Proceeding to draft synthesis." },
];

export const workflowNodes = [
  { id: "n1", label: "Ingest Query", x: 8, y: 50, status: "done" },
  { id: "n2", label: "Plan", x: 24, y: 50, status: "done" },
  { id: "n3", label: "Web Search", x: 44, y: 22, status: "done" },
  { id: "n4", label: "Memory Recall", x: 44, y: 50, status: "active" },
  { id: "n5", label: "Code Execution", x: 44, y: 78, status: "active" },
  { id: "n6", label: "Reflect", x: 66, y: 35, status: "pending" },
  { id: "n7", label: "Synthesize", x: 66, y: 65, status: "pending" },
  { id: "n8", label: "Deliver", x: 88, y: 50, status: "pending" },
] as const;

export const workflowEdges = [
  ["n1", "n2"], ["n2", "n3"], ["n2", "n4"], ["n2", "n5"],
  ["n3", "n6"], ["n4", "n6"], ["n4", "n7"], ["n5", "n7"],
  ["n6", "n8"], ["n7", "n8"],
] as const;

export const telemetryData = Array.from({ length: 30 }, (_, i) => ({
  t: i,
  tokens: 800 + Math.sin(i / 3) * 400 + Math.random() * 200,
  latency: 200 + Math.cos(i / 4) * 80 + Math.random() * 40,
  agents: 3 + Math.floor(Math.sin(i / 5) * 2 + 2),
}));

export const memoryNodes = [
  { id: "m1", label: "Quantum Computing", type: "semantic", weight: 0.94 },
  { id: "m2", label: "Error Correction", type: "semantic", weight: 0.91 },
  { id: "m3", label: "User Session a14f", type: "episodic", weight: 0.86 },
  { id: "m4", label: "IBM Heron Specs", type: "factual", weight: 0.82 },
  { id: "m5", label: "Surface Codes", type: "semantic", weight: 0.78 },
  { id: "m6", label: "Prior Analysis 11/14", type: "episodic", weight: 0.71 },
  { id: "m7", label: "User Preference: charts", type: "procedural", weight: 0.68 },
];

export const sidebarModules = [
  { id: "dashboard", label: "Orchestration", icon: "grid" },
  { id: "agents", label: "Agents", icon: "users" },
  { id: "workflows", label: "Workflows", icon: "git" },
  { id: "reasoning", label: "Reasoning", icon: "brain" },
  { id: "memory", label: "Memory", icon: "database" },
  { id: "documents", label: "Documents", icon: "file" },
  { id: "code", label: "Code", icon: "terminal" },
  { id: "telemetry", label: "Telemetry", icon: "activity" },
  { id: "settings", label: "Settings", icon: "settings" },
] as const;
