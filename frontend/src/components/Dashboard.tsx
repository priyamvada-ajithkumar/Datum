import { useEffect, useState } from "react";
import { askDatum, getOverview } from "../api";
import type { Correlation, Kpi, Overview, Profile, Signal } from "../types";
import { BreakdownBar, Sparkline, TrendChart, useColors } from "./charts";
import { Card, CardTitle, humanFmt, IconButton, SectionLabel, ThemeToggle } from "./ui";

export default function Dashboard({ profile, onReset }: { profile: Profile; onReset: () => void }) {
  const [data, setData] = useState<Overview | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setData(null);
    getOverview(profile.id)
      .then(setData)
      .catch((e) => setError(e.message));
  }, [profile.id]);

  return (
    <div className="mx-auto max-w-7xl px-6 py-8">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold" style={{ color: "var(--text)" }}>
            Overview
          </h1>
          <div className="mono mt-1 text-xs" style={{ color: "var(--faint)" }}>
            {profile.name} · {profile.rows.toLocaleString()} rows · {profile.cols} columns
          </div>
        </div>
        <div className="flex shrink-0 gap-2">
          <ThemeToggle />
          <IconButton onClick={onReset} title="Upload a new dataset">
            ↻ New file
          </IconButton>
        </div>
      </div>

      <AskBar id={profile.id} />

      {error && <Card className="mt-6">⚠ {error}</Card>}
      {!data && !error && <Skeleton />}

      {data && (
        <div className="fade-up">
          <SectionLabel>Key metrics</SectionLabel>
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-5">
            {data.kpis.map((k) => (
              <KpiCard key={k.label} kpi={k} />
            ))}
          </div>

          <SectionLabel>Performance</SectionLabel>
          <div className="grid gap-4 lg:grid-cols-3">
            <Card className="lg:col-span-2">
              <CardTitle>{data.trend ? `${data.trend.label} over time` : "Trend"}</CardTitle>
              <div className="mt-3">
                {data.trend ? (
                  <TrendChart data={data.trend.data} />
                ) : (
                  <Muted>No date column for a trend.</Muted>
                )}
              </div>
            </Card>
            <SignalRail signals={data.signals} />
          </div>

          <div className="mt-4 grid gap-4 lg:grid-cols-3">
            <Card>
              <CardTitle>
                {data.breakdown ? `${data.breakdown.metric} by ${data.breakdown.category}` : "Breakdown"}
              </CardTitle>
              <div className="mt-3">
                {data.breakdown ? (
                  <BreakdownBar data={data.breakdown.data} />
                ) : (
                  <Muted>Need a category + numeric column.</Muted>
                )}
              </div>
            </Card>
            <Card>
              <CardTitle>Review sentiment</CardTitle>
              <div className="mt-3">
                {data.sentiment ? (
                  <SentimentBars s={data.sentiment} />
                ) : (
                  <Muted>No free-text column detected.</Muted>
                )}
              </div>
            </Card>
            <Card>
              <CardTitle>Top correlations</CardTitle>
              <div className="mt-3">
                <CorrelationList items={data.correlations} />
              </div>
            </Card>
          </div>

          <SectionLabel>Recent records</SectionLabel>
          <RecentTable rows={data.recent} columns={data.columns} />
        </div>
      )}
    </div>
  );
}

function Muted({ children }: { children: React.ReactNode }) {
  return (
    <div className="py-6 text-sm" style={{ color: "var(--muted)" }}>
      {children}
    </div>
  );
}

function KpiCard({ kpi }: { kpi: Kpi }) {
  const c = useColors();
  const up = (kpi.delta ?? 0) >= 0;
  return (
    <Card className="!p-4">
      <div className="mono text-[0.6rem] font-semibold uppercase tracking-wider" style={{ color: "var(--faint)" }}>
        {kpi.label}
        {kpi.outlier && <span style={{ color: "var(--warn)" }}> · outlier</span>}
      </div>
      <div className="mono mt-1.5 text-2xl font-bold leading-none" style={{ color: "var(--text)" }}>
        {kpi.value}
      </div>
      <div className="mt-3 flex items-end justify-between">
        {kpi.delta != null && (
          <span className="mono text-xs font-semibold" style={{ color: up ? c.seq[4] : "var(--bad)" }}>
            {up ? "▲" : "▼"} {Math.abs(kpi.delta).toFixed(1)}%
          </span>
        )}
        {kpi.spark && kpi.spark.length > 1 && (
          <div className="h-7 w-16">
            <Sparkline data={kpi.spark} color={c.accent} />
          </div>
        )}
      </div>
    </Card>
  );
}

const SEV: Record<Signal["severity"], string> = { hi: "var(--bad)", md: "var(--warn)", lo: "var(--accent)" };

function SignalRail({ signals }: { signals: Signal[] }) {
  return (
    <Card>
      <div className="flex items-center gap-2">
        <span
          className="flex h-6 w-6 items-center justify-center rounded-md text-sm"
          style={{ background: "var(--accent-soft)", color: "var(--accent)" }}
        >
          ✦
        </span>
        <span className="text-[0.86rem] font-semibold" style={{ color: "var(--text)" }}>
          What Datum found
        </span>
      </div>
      <div className="mt-2">
        {signals.map((s, i) => (
          <div
            key={i}
            className="flex gap-2.5 border-t py-2.5 first:border-t-0"
            style={{ borderColor: "var(--border)" }}
          >
            <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full" style={{ background: SEV[s.severity] }} />
            <div>
              <div
                className="text-[0.79rem] leading-snug"
                style={{ color: "var(--text2)" }}
                dangerouslySetInnerHTML={{ __html: s.body }}
              />
              <div className="mono mt-0.5 text-[0.58rem]" style={{ color: "var(--faint)" }}>
                {s.meta}
              </div>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
}

function CorrelationList({ items }: { items: Correlation[] }) {
  if (!items.length)
    return <Muted>No strong correlations — the numeric columns move largely independently.</Muted>;
  return (
    <div>
      {items.map((c, i) => {
        const color = c.pearson >= 0.2 ? "var(--ok)" : c.pearson <= -0.2 ? "var(--bad)" : "var(--muted)";
        return (
          <div
            key={i}
            className="flex items-center justify-between gap-2 border-b py-2 last:border-b-0"
            style={{ borderColor: "var(--border)" }}
          >
            <span className="text-[0.82rem]" style={{ color: "var(--text2)" }}>
              {c.a} <span style={{ color: "var(--faint)" }}>↔</span> {c.b}
            </span>
            <span className="flex items-center gap-2">
              <span className="mono text-[0.8rem] font-semibold" style={{ color }}>
                {c.pearson >= 0 ? "+" : "−"}
                {Math.abs(c.pearson).toFixed(2)}
              </span>
              <span className="text-[0.62rem] uppercase tracking-wide" style={{ color: "var(--muted)" }}>
                {c.strength}
                {c.nonlinear && " · non-linear"}
              </span>
            </span>
          </div>
        );
      })}
    </div>
  );
}

function SentimentBars({ s }: { s: { positive: number; neutral: number; negative: number } }) {
  const total = s.positive + s.neutral + s.negative || 1;
  const rows: [string, number, string][] = [
    ["Positive", s.positive, "var(--ok)"],
    ["Neutral", s.neutral, "var(--warn)"],
    ["Negative", s.negative, "var(--bad)"],
  ];
  return (
    <div className="space-y-3 py-2">
      {rows.map(([label, val, color]) => (
        <div key={label}>
          <div className="mb-1 flex justify-between text-xs" style={{ color: "var(--muted)" }}>
            <span>{label}</span>
            <span className="mono">{val}</span>
          </div>
          <div className="h-2 overflow-hidden rounded-full" style={{ background: "var(--surface3)" }}>
            <div className="h-full rounded-full" style={{ width: `${(val / total) * 100}%`, background: color }} />
          </div>
        </div>
      ))}
    </div>
  );
}

function RecentTable({ rows, columns }: { rows: Record<string, unknown>[]; columns: string[] }) {
  const cols = columns.slice(0, 7);
  return (
    <div className="overflow-x-auto rounded-2xl border" style={{ borderColor: "var(--border)" }}>
      <table className="w-full text-sm">
        <thead>
          <tr style={{ background: "var(--surface2)" }}>
            {cols.map((c) => (
              <th
                key={c}
                className="mono px-4 py-2.5 text-left text-[0.6rem] font-semibold uppercase tracking-wider"
                style={{ color: "var(--faint)" }}
              >
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i} className="border-t" style={{ borderColor: "var(--border)" }}>
              {cols.map((c) => (
                <td key={c} className="px-4 py-2.5" style={{ color: "var(--text2)" }}>
                  {fmtCell(r[c])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function fmtCell(v: unknown): string {
  if (v == null) return "—";
  if (typeof v === "number") return humanFmt(v);
  return String(v).slice(0, 40);
}

function AskBar({ id }: { id: string }) {
  const [q, setQ] = useState("");
  const [answer, setAnswer] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  async function run() {
    if (!q.trim()) return;
    setBusy(true);
    setErr(null);
    setAnswer(null);
    try {
      setAnswer((await askDatum(id, q)).answer);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Request failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mt-5">
      <input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && run()}
        placeholder="Ask Datum anything about this data…  ⌘K"
        className="w-full rounded-xl border px-4 py-3 text-sm outline-none"
        style={{ background: "var(--surface2)", borderColor: "var(--border)", color: "var(--text)" }}
      />
      {busy && (
        <div className="mt-2 text-sm" style={{ color: "var(--muted)" }}>
          Datum is thinking…
        </div>
      )}
      {err && (
        <div className="mt-2 text-sm" style={{ color: "var(--bad)" }}>
          {err}
        </div>
      )}
      {answer && (
        <Card className="mt-2">
          <div className="whitespace-pre-wrap text-sm leading-relaxed" style={{ color: "var(--text2)" }}>
            {answer}
          </div>
        </Card>
      )}
    </div>
  );
}

function Skeleton() {
  return (
    <div className="mt-8 grid grid-cols-2 gap-3 md:grid-cols-5">
      {Array.from({ length: 5 }).map((_, i) => (
        <div
          key={i}
          className="h-28 animate-pulse rounded-2xl border"
          style={{ background: "var(--surface2)", borderColor: "var(--border)" }}
        />
      ))}
    </div>
  );
}
