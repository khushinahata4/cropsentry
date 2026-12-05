import assert from "node:assert/strict";
import test from "node:test";
import { prepareQuery } from "../lib/advisory/query.ts";
import { retrieve } from "../lib/advisory/retrieve.ts";

test("the latest topic decides which crop guidance gets selected", () => {
  const earlier = ["Why are my rice leaves yellow?"];
  for (const [question, topic, expected] of [
    ["How do I check my PM-KISAN payment?", "scheme", "pm-kisan-payment"],
    ["Should I irrigate paddy during flowering?", "water", "rice-flowering-water"],
    ["Why are these spots on my tomato?", "health", "tomato-spots"],
    ["धान में यूरिया कितनी मात्रा में डालें?", "soil", "nutrient-rate"],
    ["ಭತ್ತದ ಹಳೆಯ ಎಲೆಗಳು ಹಳದಿ ಆಗಿವೆ", "health", "rice-yellowing"],
  ]) {
    const query = prepareQuery(question, earlier);
    assert.equal(query.topic, topic);
    assert.equal(query.contextUsed, false);
    const evidence = retrieve(query, "Karnataka");
    assert.equal(evidence[0]?.id, expected);
    assert(evidence.every(({ topic: selected }) => selected === topic));
  }
});

test("a short symptom follow-up keeps the relevant crop and drops unrelated older topics", () => {
  const query = prepareQuery("It is patchy", [
    "When is my PM-KISAN payment?", "Why are my rice leaves turning yellow?", "The older ones first.",
  ]);
  assert.equal(query.crop, "rice");
  assert.equal(query.contextUsed, true);
  assert.doesNotMatch(query.text, /KISAN/);
  assert.equal(retrieve(query, "Odisha")[0]?.id, "rice-yellowing");
  const management = prepareQuery("What can I do to improve it?", [
    "Why are my rice leaves turning yellow?", "It is patchy.",
  ]);
  assert.match(management.text, /It is patchy/);
  assert.equal(retrieve(management, "Odisha")[0]?.id, "rice-yellowing");
  assert.deepEqual(retrieve(prepareQuery("What is the fastest train?"), "Odisha"), []);
});
