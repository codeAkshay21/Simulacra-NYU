import type {
  CampusMapData,
  CampusPreset,
  CampusRun,
  CampusRunRequest,
  ScenarioPreset,
} from "@/types/campus";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    let detail = `${response.status} ${response.statusText}`;
    try {
      const body = (await response.json()) as { detail?: unknown };
      if (typeof body.detail === "string") detail = body.detail;
    } catch {
      // keep the status text
    }
    throw new Error(detail);
  }
  return (await response.json()) as T;
}

export const campusApi = {
  campuses: () => request<CampusPreset[]>("/presets/campuses"),
  scenarios: (campusId: string) =>
    request<ScenarioPreset[]>(
      `/presets/scenarios?campus_id=${encodeURIComponent(campusId)}`,
    ),
  map: (campusId: string) =>
    request<CampusMapData>(`/campus/maps/${encodeURIComponent(campusId)}`),
  run: (body: CampusRunRequest) =>
    request<CampusRun>("/campus/runs", {
      method: "POST",
      body: JSON.stringify(body),
    }),
};
