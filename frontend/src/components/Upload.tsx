import { useRef, useState } from "react";
import { uploadDataset } from "../api";
import type { Profile } from "../types";
import { ThemeToggle } from "./ui";

const FEATURES = [
  ["K", "KPI bento", "Headline metrics auto-derived from your data, each with a delta and sparkline."],
  ["✦", "AI insight rail", "Ranked, severity-coded signals — correlations, outliers and quality flags."],
  ["~", "Top correlations", "Pearson + Spearman, ranked, with non-linear relationships flagged."],
  ["?", "Ask Datum", "Ask questions in natural language and get answers from your real values."],
];

export default function Upload({ onLoaded }: { onLoaded: (p: Profile) => void }) {
  const input = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleFile(file?: File) {
    if (!file) return;
    setBusy(true);
    setError(null);
    try {
      onLoaded(await uploadDataset(file));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl px-6 py-8">
      <div className="flex justify-end">
        <ThemeToggle />
      </div>

      <div className="fade-up mt-10 text-center">
        <div
          className="mono text-5xl font-bold tracking-tighter"
          style={{
            background: "linear-gradient(135deg, var(--accent), var(--text))",
            WebkitBackgroundClip: "text",
            backgroundClip: "text",
            color: "transparent",
          }}
        >
          datum
        </div>
        <h1 className="mt-5 text-2xl font-bold" style={{ color: "var(--text)" }}>
          Turn any spreadsheet into a living dashboard
        </h1>
        <p className="mx-auto mt-3 max-w-xl text-[0.95rem]" style={{ color: "var(--muted)" }}>
          Drop a CSV or Excel file and Datum profiles it, flags anomalies, and explains what it finds —
          automatically.
        </p>

        <div className="mx-auto mt-8 max-w-xl">
          <button
            onClick={() => input.current?.click()}
            disabled={busy}
            className="w-full rounded-2xl border-2 border-dashed px-6 py-10 text-center transition hover:-translate-y-0.5"
            style={{ borderColor: "var(--border)", background: "var(--surface)", color: "var(--text2)" }}
          >
            <div className="text-lg font-semibold" style={{ color: "var(--text)" }}>
              {busy ? "Analysing…" : "⬆  Upload a CSV or Excel file"}
            </div>
            <div className="mono mt-1 text-xs" style={{ color: "var(--faint)" }}>
              500MB per file · CSV, XLSX
            </div>
          </button>
          <input
            ref={input}
            type="file"
            accept=".csv,.xlsx"
            className="hidden"
            onChange={(e) => handleFile(e.target.files?.[0])}
          />
          {error && (
            <div
              className="mt-3 rounded-lg border px-4 py-3 text-sm"
              style={{ borderColor: "var(--bad)", color: "var(--bad)", background: "var(--surface)" }}
            >
              ⚠ {error}
            </div>
          )}
        </div>
      </div>

      <div className="mono mt-16 text-center text-[0.64rem] font-semibold uppercase tracking-[0.22em]" style={{ color: "var(--accent)" }}>
        data intelligence
      </div>
      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {FEATURES.map(([ic, h, p]) => (
          <div
            key={h}
            className="fade-up rounded-2xl border p-5"
            style={{ background: "var(--surface)", borderColor: "var(--border)" }}
          >
            <div
              className="mono flex h-9 w-9 items-center justify-center rounded-lg font-bold"
              style={{ background: "var(--accent-soft)", color: "var(--accent)" }}
            >
              {ic}
            </div>
            <h5 className="mt-3 text-[0.95rem] font-semibold" style={{ color: "var(--text)" }}>
              {h}
            </h5>
            <p className="mt-1 text-sm leading-relaxed" style={{ color: "var(--muted)" }}>
              {p}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
