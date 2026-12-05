export const soilFields = [
  "surface", "shallow", "middle", "deep", "meanTemp", "maxTemp", "minTemp", "humidity", "wind", "rain",
] as const;

export type SoilObservation = { date: string } & Record<(typeof soilFields)[number], number>;
export type PredictionInput =
  | { kind: "soil"; observations: SoilObservation[] }
  | { kind: "leaf"; image: string };

export function parsePrediction(value: unknown): PredictionInput | undefined {
  if (!value || typeof value !== "object") return;
  const input = value as Record<string, unknown>;
  if (input.kind === "leaf" && typeof input.image === "string" && input.image.length <= 1_067_000 &&
      /^(?:\/9j\/|iVBORw0KGgo)[A-Za-z0-9+/]*={0,2}$/.test(input.image)) {
    return { kind: "leaf", image: input.image };
  }
  if (input.kind !== "soil" || !Array.isArray(input.observations) || input.observations.length !== 2) return;
  const rows: SoilObservation[] = [];
  for (const value of input.observations) {
    if (!value || typeof value !== "object") return;
    const row = value as Record<string, unknown>;
    if (typeof row.date !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(row.date)) return;
    if (!soilFields.every((field) => typeof row[field] === "number" && Number.isFinite(row[field]))) return;
    const values = Object.fromEntries(soilFields.map((field) => [field, row[field]]));
    rows.push({ date: row.date, ...values } as SoilObservation);
  }
  return { kind: "soil", observations: rows };
}
