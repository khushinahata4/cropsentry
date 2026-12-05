import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { neon } from "@neondatabase/serverless";
import { embed, embeddingKey, embeddingModel } from "../lib/advisory/embedding.ts";
import { passages, type Passage } from "../lib/advisory/knowledge.ts";
import { states } from "../lib/advisory/options.ts";

function validPassage(value: unknown): value is Passage {
  if (!value || typeof value !== "object") return false;
  const item = value as Record<string, unknown>;
  const required = ["id", "title", "publisher", "url", "scope", "keywords", "text"];
  if (!required.every((key) => typeof item[key] === "string" && item[key].trim())) return false;
  if (!/^[a-z0-9-]{1,100}$/.test(String(item.id)) || String(item.text).length > 3500) return false;
  if (item.states !== undefined &&
    (!Array.isArray(item.states) || !item.states.length || item.states.some((state) => !states.includes(state)))) return false;
  try {
    const link = new URL(String(item.url));
    return link.protocol === "https:" && !link.username && !link.password;
  } catch {
    return false;
  }
}

const database = process.env.DATABASE_URL;
const model = embeddingModel();
if (!database || !model || !embeddingKey()) {
  throw new Error("Configure DATABASE_URL, ADVISORY_EMBEDDING_MODEL and an embedding API key");
}

const path = process.argv[2];
const external: unknown = path ? JSON.parse(await readFile(path, "utf8")) : [];
if (!Array.isArray(external) || !external.every(validPassage)) throw new Error("Invalid reviewed advisory file");
const corpus: Passage[] = [...passages, ...external];
if (new Set(corpus.map(({ id }) => id)).size !== corpus.length) throw new Error("Duplicate advisory ID");

const sql = neon(database);
await sql`CREATE EXTENSION IF NOT EXISTS vector`;
await sql`
  CREATE TABLE IF NOT EXISTS advisory_passages (
    id text NOT NULL,
    embedding_model text NOT NULL,
    fingerprint text NOT NULL,
    states text[],
    passage jsonb NOT NULL,
    embedding vector(768) NOT NULL,
    PRIMARY KEY (id, embedding_model)
  )
`;

let updated = 0;
for (const passage of corpus) {
  const json = JSON.stringify(passage);
  const fingerprint = createHash("sha256").update(json).digest("hex");
  const unchanged = await sql`
    SELECT 1 FROM advisory_passages
    WHERE id = ${passage.id} AND embedding_model = ${model} AND fingerprint = ${fingerprint}
  `;
  if (unchanged.length) continue;
  const vector = await embed(
    [passage.title, passage.scope, passage.keywords, passage.text].join("\n"),
    "RETRIEVAL_DOCUMENT",
    AbortSignal.timeout(20_000),
  );
  await sql`
    INSERT INTO advisory_passages (id, embedding_model, fingerprint, states, passage, embedding)
    VALUES (${passage.id}, ${model}, ${fingerprint}, ${passage.states ?? null}, ${json}::jsonb, ${vector}::vector)
    ON CONFLICT (id, embedding_model) DO UPDATE SET
      fingerprint = EXCLUDED.fingerprint, states = EXCLUDED.states,
      passage = EXCLUDED.passage, embedding = EXCLUDED.embedding
  `;
  updated++;
}
console.log(`Indexed ${updated} new or updated passages from ${corpus.length} submitted.`);
