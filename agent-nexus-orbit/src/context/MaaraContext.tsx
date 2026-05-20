import { createContext, useContext, type ReactNode } from "react";
import { useMaara } from "@/hooks/use-maara";

type MaaraContextValue = ReturnType<typeof useMaara>;

const MaaraContext = createContext<MaaraContextValue | null>(null);

export function MaaraProvider({ children }: { children: ReactNode }) {
  const value = useMaara();
  return <MaaraContext.Provider value={value}>{children}</MaaraContext.Provider>;
}

export function useMaaraContext() {
  const ctx = useContext(MaaraContext);
  if (!ctx) throw new Error("useMaaraContext must be used within MaaraProvider");
  return ctx;
}
