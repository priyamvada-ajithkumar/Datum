import type { Overview, Profile } from "./types";

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const detail = await res
      .json()
      .then((d) => d.detail)
      .catch(() => null);
    throw new Error(detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export function uploadDataset(file: File): Promise<Profile> {
  const form = new FormData();
  form.append("file", file);
  return fetch("/api/datasets", { method: "POST", body: form }).then(handle<Profile>);
}

export function getOverview(id: string): Promise<Overview> {
  return fetch(`/api/datasets/${id}/overview`).then(handle<Overview>);
}

export function askDatum(id: string, question: string): Promise<{ answer: string }> {
  return fetch(`/api/datasets/${id}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  }).then(handle<{ answer: string }>);
}
