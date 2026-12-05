import { passages, type Passage } from "./knowledge.ts";
import type { State } from "./options.ts";
import { tokens, type AdvisoryQuery } from "./query.ts";

const index = passages.map((passage) => {
  const primary = tokens(passage.keywords);
  const content = tokens([passage.title, passage.text].join(" "));
  return { passage, primary, content };
});

const frequency = new Map<string, number>();
for (const { primary } of index) {
  for (const word of primary) frequency.set(word, (frequency.get(word) ?? 0) + 1);
}

export function matchesScope(passage: Passage, query: AdvisoryQuery, state: State) {
  return (!passage.states || passage.states.includes(state)) &&
    (!passage.crops || !query.crop || passage.crops.includes(query.crop)) &&
    (!passage.topic || !query.topic || passage.topic === query.topic);
}

export function retrieve(query: AdvisoryQuery, state: State): Passage[] {
  const latest = tokens(query.latest);
  const words = tokens(query.text);
  return index.flatMap(({ passage, primary, content }) => {
    if (!matchesScope(passage, query, state)) return [];
    let score = 0;
    let keywordMatches = 0;
    for (const word of words) {
      const weight = latest.has(word) ? 1 : .45;
      if (primary.has(word)) {
        score += weight * (1 + Math.log(index.length / (frequency.get(word) ?? 1)));
        keywordMatches++;
      } else if (content.has(word)) {
        score += weight * .15;
      }
    }
    if (!keywordMatches) return [];
    if (query.crop && passage.crops?.includes(query.crop)) score += 2.5;
    if (query.topic === passage.topic && query.topic) score += 1.25;
    if (passage.states) score += 1;
    return [{ passage, score }];
  }).sort((a, b) => b.score - a.score)
    .filter(({ score }, _, ranked) => score >= ranked[0].score * .55)
    .slice(0, 3)
    .map(({ passage }) => passage);
}
