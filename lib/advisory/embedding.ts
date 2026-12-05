export const dimensions = 768;

export function embeddingModel() {
  return process.env.ADVISORY_EMBEDDING_MODEL?.trim() || "gemini-embedding-001";
}

export function embeddingKey() {
  return process.env.ADVISORY_EMBEDDING_API_KEY?.trim() || process.env.GEMINI_API_KEY?.trim();
}

export async function embed(text: string, kind: "RETRIEVAL_QUERY" | "RETRIEVAL_DOCUMENT", signal: AbortSignal) {
  const model = embeddingModel();
  const key = embeddingKey();
  if (!model || !/^[a-zA-Z0-9._-]+$/.test(model) || !key) {
    throw new Error("Embedding configuration is incomplete");
  }
  const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:embedContent`, {
    method: "POST",
    headers: { "x-goog-api-key": key, "content-type": "application/json" },
    body: JSON.stringify({
      content: { parts: [{ text }] },
      taskType: kind,
      outputDimensionality: dimensions,
    }),
    signal,
    cache: "no-store",
  });
  if (!response.ok) throw new Error(`Embeddings HTTP ${response.status}`);
  const data = await response.json();
  const values = data.embedding?.values;
  if (!Array.isArray(values) || values.length !== dimensions || !values.every(Number.isFinite)) {
    throw new Error("Invalid embedding");
  }
  return JSON.stringify(values);
}
