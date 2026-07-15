import type { ReactNode } from "react";
import { useTheme } from "../theme";

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <div
      className={`rounded-2xl border p-5 ${className}`}
      style={{ background: "var(--surface)", borderColor: "var(--border)", boxShadow: "var(--shadow)" }}
    >
      {children}
    </div>
  );
}

export function SectionLabel({ children }: { children: ReactNode }) {
  return (
    <div className="mono mb-3 mt-6 flex items-center gap-3 text-[0.68rem] font-semibold uppercase tracking-[0.16em]">
      <span className="inline-block h-3 w-[3px] rounded-sm" style={{ background: "var(--accent)" }} />
      <span style={{ color: "var(--faint)" }}>{children}</span>
      <span className="h-px flex-1" style={{ background: "var(--border)" }} />
    </div>
  );
}

export function CardTitle({ children }: { children: ReactNode }) {
  return (
    <span className="text-[0.86rem] font-semibold" style={{ color: "var(--text)" }}>
      {children}
    </span>
  );
}

export function IconButton({
  onClick,
  title,
  children,
}: {
  onClick: () => void;
  title: string;
  children: ReactNode;
}) {
  return (
    <button
      onClick={onClick}
      title={title}
      className="flex h-9 items-center justify-center gap-1.5 rounded-lg border px-3 text-sm font-medium transition hover:-translate-y-px"
      style={{ background: "var(--surface2)", borderColor: "var(--border)", color: "var(--text2)" }}
    >
      {children}
    </button>
  );
}

export function ThemeToggle() {
  const { theme, toggle } = useTheme();
  return (
    <IconButton onClick={toggle} title="Switch light / dark theme">
      {theme === "dark" ? "☀" : "🌙"}
    </IconButton>
  );
}

export function humanFmt(x: number): string {
  const a = Math.abs(x);
  if (a >= 1e9) return `${(x / 1e9).toFixed(2)}B`;
  if (a >= 1e6) return `${(x / 1e6).toFixed(2)}M`;
  if (a >= 1e3) return `${(x / 1e3).toFixed(1)}K`;
  if (Number.isInteger(x)) return x.toLocaleString();
  return x.toFixed(2);
}
