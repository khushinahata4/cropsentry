import { createHash } from "node:crypto";
import { neon } from "@neondatabase/serverless";
import { embed, embeddingKey, embeddingModel } from "./embedding.ts";
import bundled from "./bundled-vectors.json";
import { passages, type Passage } from "./knowledge.ts";
import type { State } from "./options.ts";
import type { AdvisoryQuery } from "./query.ts";
import { matchesScope, retrieve } from "./retrieve.ts";

const bundledVectors: Record<string, number[]> = bundled.vectors;
const cache = new Map<string, { vector: string; expires: number }>();

function cosine(query: number[], doc: number[]) {
  let dot = 0;
  let left = 0;
  let right = 0;
  for (let index = 0; index < query.length; index++) {
    dot += query[index] * doc[index];
    left += query[index] ** 2;
    right += doc[index] ** 2;
  }
  return left && right ? dot / Math.sqrt(left * right) : 0;
}

async function queryVector(query: AdvisoryQuery, model: string, signal: AbortSignal) {
  const key = createHash("sha256").update(model + "\n" + query.text).digest("hex");
  const cached = cache.get(key);
  if (cached && cached.expires > Date.now()) return cached.vector;
  const vector = await embed(query.text, "RETRIEVAL_QUERY", signal);
  cache.delete(key);
  if (cache.size >= 128) {
    const oldest = cache.keys().next().value;
    if (oldest) cache.delete(oldest);
  }
  cache.set(key, { vector, expires: Date.now() + 5 * 60_000 });
  return vector;
}

export async function gatherEvidence(query: AdvisoryQuery, state: State, requestSignal: AbortSignal): Promise<Passage[]> {
  const lexical = retrieve(query, state);
  const model = embeddingModel();
  const database = process.env.DATABASE_URL;
  if (!embeddingKey() || !query.text || (!database && model !== bundled.model)) return lexical;

  const signal = AbortSignal.any([requestSignal, AbortSignal.timeout(2500)]);
  let semantic: { passage: Passage; similarity: number }[];
  try {
    const vector = await queryVector(query, model, signal);
    const parsed = JSON.parse(vector) as number[];
    semantic = model === bundled.model ? passages.flatMap((passage) => {
      const doc = bundledVectors[passage.id];
      if (!doc || !matchesScope(passage, query, state)) return [];
      return [{ passage, similarity: cosine(parsed, doc) }];
    }) : [];
    if (database) {
      try {
        const sql = neon(database, { fetchOptions: { signal } });
        const rows = await sql`
          SELECT passage, embedding <=> ${vector}::vector AS distance
          FROM advisory_passages
          WHERE embedding_model = ${model}
            AND (states IS NULL OR ${state} = ANY(states))
          ORDER BY embedding <=> ${vector}::vector
          LIMIT 8
        `;
        for (const row of rows) {
          const passage = row.passage as Passage;
          if (matchesScope(passage, query, state)) semantic.push({ passage, similarity: 1 - Number(row.distance) });
        }
      } catch {
        // The bundled search still works if the external library is unreachable.
      }
    }
  } catch {
    return lexical;
  }

  const minSimilarity = Number(process.env.ADVISORY_MIN_SIMILARITY ?? "0.68");
  const candidates = new Map<string, { passage: Passage; score: number }>();
  lexical.forEach((passage, rank) => candidates.set(passage.id, { passage, score: 1 / (rank + 1) }));
  const seen = new Set<string>();
  const vectors = semantic
    .filter(({ similarity }) => similarity >= minSimilarity)
    .sort((a, b) => b.similarity - a.similarity)
    .filter(({ passage }) => !seen.has(passage.id) && seen.add(passage.id))
    .slice(0, 4);
  vectors.forEach(({ passage }, rank) => {
    const score = (candidates.get(passage.id)?.score ?? 0) + .85 / (rank + 1);
    candidates.set(passage.id, { passage, score });
  });
  return [...candidates.values()]
    .sort((a, b) => b.score - a.score)
    .slice(0, 3)
    .map(({ passage }) => passage);
}
