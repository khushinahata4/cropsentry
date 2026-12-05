import { createCipheriv, createDecipheriv, createHash, randomBytes } from "node:crypto";
import type { AdvisoryInput } from "./options";

type SoilPrediction = {
  kind: "soil"; model: "Random Forest"; source: string; observationDate: string;
  predictionDate: string; moisture: number; unit: "m³/m³"; depth: string; coverage: string;
};
type LeafPrediction = {
  kind: "leaf"; model: "MobileNetV2"; candidates: { label: string; score: number }[]; uncertain: boolean;
};
type Prediction = SoilPrediction | LeafPrediction;
type InferenceResult = { prediction?: Prediction; reason?: string; token?: string };

function readToken(value: string | undefined, key: Buffer, fingerprint: string): InferenceResult | undefined {
  if (!value) return;
  try {
    const bytes = Buffer.from(value, "base64url");
    const decipher = createDecipheriv("aes-256-gcm", key, bytes.subarray(0, 12));
    decipher.setAuthTag(bytes.subarray(12, 28));
    const payload = JSON.parse(Buffer.concat([decipher.update(bytes.subarray(28)), decipher.final()]).toString());
    if (payload.fingerprint === fingerprint && payload.expires > Date.now()) {
      return { prediction: payload.prediction, token: value };
    }
  } catch {
    // An expired, malformed or modified token is a cache miss.
  }
}

function seal(prediction: Prediction, key: Buffer, fingerprint: string) {
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", key, iv);
  const encrypted = Buffer.concat([
    cipher.update(JSON.stringify({ prediction, fingerprint, expires: Date.now() + 5 * 60_000 })),
    cipher.final(),
  ]);
  return Buffer.concat([iv, cipher.getAuthTag(), encrypted]).toString("base64url");
}

export async function runInference(input: AdvisoryInput, signal: AbortSignal): Promise<InferenceResult> {
  if (!input.predictionInput) return {};
  const url = process.env.ADVISORY_INFERENCE_URL?.replace(/\/$/, "");
  const secret = process.env.ADVISORY_INFERENCE_KEY;
  if (!url || !secret) return { reason: "inference_unavailable" };
  const { kind, ...values } = input.predictionInput;
  const body = JSON.stringify({
    ...values, source: kind === "soil" ? "era5-land-nasa-power" : undefined,
    state: input.state, district: input.district ?? "",
  });
  const fingerprint = createHash("sha256").update(kind + body).digest("hex");
  const key = createHash("sha256").update("cropsentry-review-token:" + secret).digest();
  const previous = readToken(input.predictionToken, key, fingerprint);
  if (previous) return previous;
  try {
    const response = await fetch(`${url}/${kind}`, {
      method: "POST",
      headers: { authorization: `Bearer ${secret}`, "content-type": "application/json" },
      body, signal, cache: "no-store",
    });
    if (!response.ok) return { reason: "inference_unavailable" };
    const result = await response.json();
    if (result.status === "unavailable" && /^[a-z_]{1,55}$/.test(result.reason)) {
      return { reason: result.reason };
    }
    if (result.status !== "ok" || result.kind !== kind) return { reason: "inference_unavailable" };
    const prediction = result as Prediction;
    return { prediction, token: seal(prediction, key, fingerprint) };
  } catch {
    return { reason: "inference_unavailable" };
  }
}


const photoResults = ["dark", "bright", "low_detail", "no_obvious_issue", "invalid"] as const;
export type PhotoQuality = (typeof photoResults)[number];

export async function checkPhotoQuality(image: string, signal: AbortSignal): Promise<PhotoQuality | undefined> {
  const url = process.env.ADVISORY_INFERENCE_URL?.replace(/\/$/, "");
  const secret = process.env.ADVISORY_INFERENCE_KEY;
  if (!url || !secret) return;
  try {
    const response = await fetch(`${url}/leaf-quality`, {
      method: "POST",
      headers: { authorization: `Bearer ${secret}`, "content-type": "application/json" },
      body: JSON.stringify({ image }),
      cache: "no-store",
      signal,
    });
    if (response.status === 422) return "invalid";
    if (!response.ok) return;
    const result = await response.json();
    if (photoResults.includes(result.quality)) return result.quality;
  } catch {
    // Advice based on the farmer's written symptoms remains available.
  }
}
