export type Farm = { farm_id: number; farm_name: string; location: string; area: number | null; crops: string | null; crop_count: number; updated_at: string | null };
export type FarmDetails = {
  farm_id: number; farm_name: string; location: string; area: number | null;
  crop_name: string | null; soil_type: string | null; growing_season: string | null; intended_use: string | null;
};
export type Workspace = { name: string; farms: Farm[] };

export class WorkspaceError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
  }
}

export async function workspaceRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api/workspace/${path}`, { cache: "no-store", ...init });
  const result = response.status === 204 ? undefined : await response.json().catch(() => undefined);
  if (!response.ok) throw new WorkspaceError(result?.error ?? "The farm backend is unavailable.", response.status);
  return result;
}

export function jsonRequest(data: unknown): RequestInit {
  return { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(data) };
}
