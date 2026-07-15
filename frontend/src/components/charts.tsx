import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useTheme } from "../theme";

const PALETTE = {
  dark: {
    accent: "#818cf8",
    seq: ["#818cf8", "#6366f1", "#a5b4fc", "#22d3ee", "#34d399", "#fbbf24"],
    grid: "#1d2233",
    tick: "#6b7390",
    surface: "#111320",
    border: "#262a3b",
  },
  light: {
    accent: "#6366f1",
    seq: ["#6366f1", "#4f46e5", "#818cf8", "#0891b2", "#059669", "#d97706"],
    grid: "#edeff5",
    tick: "#8a93a8",
    surface: "#ffffff",
    border: "#e0e3ec",
  },
};

export function useColors() {
  return PALETTE[useTheme().theme];
}

function TooltipBox({ c }: { c: ReturnType<typeof useColors> }) {
  return {
    contentStyle: {
      background: c.surface,
      border: `1px solid ${c.border}`,
      borderRadius: 10,
      fontSize: 12,
    },
  };
}

export function Sparkline({ data, color }: { data: number[]; color: string }) {
  const points = data.map((v, i) => ({ i, v }));
  return (
    <ResponsiveContainer width="100%" height={28}>
      <LineChart data={points}>
        <Line type="monotone" dataKey="v" stroke={color} strokeWidth={1.6} dot={false} isAnimationActive={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}

export function TrendChart({ data }: { data: { x: string; y: number; roll: number }[] }) {
  const c = useColors();
  return (
    <ResponsiveContainer width="100%" height={300}>
      <AreaChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
        <defs>
          <linearGradient id="trendFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={c.accent} stopOpacity={0.25} />
            <stop offset="100%" stopColor={c.accent} stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid stroke={c.grid} vertical={false} />
        <XAxis dataKey="x" tick={{ fill: c.tick, fontSize: 10 }} stroke={c.border} />
        <YAxis tick={{ fill: c.tick, fontSize: 10 }} stroke={c.border} />
        <Tooltip {...TooltipBox({ c })} />
        <Area type="monotone" dataKey="y" stroke={c.accent} strokeWidth={2.2} fill="url(#trendFill)" name="actual" />
        <Line type="monotone" dataKey="roll" stroke={c.seq[2]} strokeWidth={1.6} strokeDasharray="5 4" dot={false} name="avg" />
      </AreaChart>
    </ResponsiveContainer>
  );
}

export function BreakdownBar({ data }: { data: { label: string; value: number }[] }) {
  const c = useColors();
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
        <CartesianGrid stroke={c.grid} vertical={false} />
        <XAxis dataKey="label" tick={{ fill: c.tick, fontSize: 10 }} stroke={c.border} />
        <YAxis tick={{ fill: c.tick, fontSize: 10 }} stroke={c.border} />
        <Tooltip {...TooltipBox({ c })} cursor={{ fill: c.grid, opacity: 0.4 }} />
        <Bar dataKey="value" radius={[6, 6, 0, 0]}>
          {data.map((_, i) => (
            <Cell key={i} fill={c.seq[i % c.seq.length]} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
