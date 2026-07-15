export interface Column {
  name: string;
  type: string;
}

export interface Profile {
  id: string;
  name: string;
  rows: number;
  cols: number;
  quality: number;
  missing: number;
  columns: Column[];
  numeric: string[];
  categorical: string[];
  datetime: string[];
}

export interface Kpi {
  label: string;
  value: string;
  delta?: number | null;
  outlier?: boolean;
  spark?: number[];
}

export interface Signal {
  severity: "hi" | "md" | "lo";
  body: string;
  meta: string;
}

export interface Correlation {
  a: string;
  b: string;
  pearson: number;
  spearman: number;
  strength: string;
  nonlinear: boolean;
}

export interface Overview {
  kpis: Kpi[];
  signals: Signal[];
  correlations: Correlation[];
  breakdown: { category: string; metric: string; data: { label: string; value: number }[] } | null;
  trend: { label: string; data: { x: string; y: number; roll: number }[] } | null;
  sentiment: { positive: number; neutral: number; negative: number } | null;
  recent: Record<string, unknown>[];
  columns: string[];
}
