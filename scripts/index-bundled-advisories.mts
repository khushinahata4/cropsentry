import { writeFile } from "node:fs/promises";
import { embed, embeddingKey, embeddingModel } from "../lib/advisory/embedding.ts";
import { passages } from "../lib/advisory/knowledge.ts";

const model = embeddingModel();
if (!embeddingKey()) throw new Error("Configure an embedding API key");
const vectors: Record<string, number[]> = {};
for (const passage of passages) {
  const result = await embed(
    [passage.title, passage.scope, passage.keywords, passage.text].join("\n"),
    "RETRIEVAL_DOCUMENT",
    AbortSignal.timeout(15000),
  );
  vectors[passage.id] = (JSON.parse(result) as number[]).map((value) => Number(value.toFixed(6)));
}
const rows = Object.entries(vectors).map(([id, vector]) => `    ${JSON.stringify(id)}: ${JSON.stringify(vector)}`);
const file = `{\n  "model": ${JSON.stringify(model)},\n  "vectors": {\n${rows.join(",\n")}\n  }\n}\n`;
await writeFile(new URL("../lib/advisory/bundled-vectors.json", import.meta.url), file);
console.log(`Indexed ${rows.length} bundled advisory passages with ${model}.`);
