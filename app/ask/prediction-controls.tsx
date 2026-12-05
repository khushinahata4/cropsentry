"use client";

import { soilFields, type SoilObservation } from "../../lib/advisory/prediction-input";

export const measurements = [
  "0–7 cm (m³/m³)", "7–28 cm (m³/m³)", "28–100 cm (m³/m³)", "100–255 cm (m³/m³)",
  "Mean °C", "Max °C", "Min °C", "Humidity %", "Wind m/s", "Rain mm/day",
] as const;

export function parseRows(rows: string[][]): SoilObservation[] | undefined {
  if (rows.length !== 2 || rows.some((row) => row.length !== 11 || row.some((value) => !value.trim()))) return;
  return rows.map(([date, ...values]) => ({
    date, ...Object.fromEntries(soilFields.map((field, index) => [field, Number(values[index])])),
  } as SoilObservation));
}

export async function encodePhoto(file: File): Promise<string> {
  if (!["image/jpeg", "image/png"].includes(file.type) || file.size > 8_000_000) throw new Error("Invalid image");
  const image = await createImageBitmap(file);
  try {
    if (Math.min(image.width, image.height) < 96) throw new Error("Small image");
    const scale = Math.min(1, 1024 / Math.max(image.width, image.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(image.width * scale);
    canvas.height = Math.round(image.height * scale);
    const context = canvas.getContext("2d", { alpha: false });
    if (!context) throw new Error("Canvas unavailable");
    context.drawImage(image, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL("image/jpeg", .82).split(",")[1];
  } finally {
    image.close();
  }
}
