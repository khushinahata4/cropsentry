export type Topic = "health" | "water" | "soil" | "weather" | "scheme";

export function tokens(text: string) {
  return new Set(text.normalize("NFKC").toLowerCase().match(/[\p{L}\p{M}\p{N}]+/gu) ?? []);
}

const terms: Record<Topic, string> = {
  health: "yellow yellowing pest insects disease blight wilt wilting spots spot lesion lesions stripe streak streaks moth borer blast damaged fungus bacterial patches patchy kharab peela rog keeda पीला पीली पीले पीलापन धब्बे मुरझाना खुरदरी कीट रोग झुलसा ಹಳದಿ ಹಳದಿಯಾಗಿವೆ ಕಲೆ ಕಲೆಗಳು ಕೀಟ ರೋಗ ಬಾಡುವಿಕೆ ತೇಪೆ",
  water: "water irrigation irrigate watering flooded drainage drain sinchai neeru ನೀರು ನೀರಾವರಿ सिंचाई सिंचाईकर पानी",
  soil: "fertilizer fertiliser nitrogen urea npk nutrients nutrient compost soil ph manure salinity mitti khaad urvarak यूरिया उर्वरक खाद मिट्टी पोषक गೊಬ್ಬर ಮಣ್ಣು ಗೊಬ್ಬರ ಪೋಷಕಾಂಶ ಯೂರಿಯಾ",
  weather: "weather forecast rain rainfall rains frost wind barish baarish mausam मौसम पूर्वानुमान बारिश वर्षा ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಮಳೆ ಗಾಳಿ",
  scheme: "pmkisan kisan samman nidhi ekyc installment instalment subsidy pension योजना किसान किस्त ईकेवाईसी कಿಸಾನ್ ಕಿಸಾನ್ ಯೋಜನೆ ಕಂತು",
};
const topicTerms = Object.entries(terms).map(([topic, words]) => [topic as Topic, tokens(words)] as const);
const crops = [
  ["rice", /\b(rice|paddy|dhan|dhaan|bhatta|bhattakke)\b|धान|भात|ಭತ್ತ|ಅಕ್ಕಿ/i],
  ["tomato", /\b(tomato(?:es)?|tamatar)\b|टमाटर|ಟೊಮೇಟೊ|ಟೊಮ್ಯಾಟೊ/i],
  ["wheat", /\b(wheat|gehun)\b|गेहूं|गेहूँ|ಗೋಧಿ/i],
  ["maize", /\b(maize|corn|makka)\b|मक्का|ಮೆಕ್ಕೆಜೋಳ/i],
  ["cotton", /\b(cotton|kapas)\b|कपास|ಹತ್ತಿ/i],
  ["potato", /\b(potato(?:es)?|aloo)\b|आलू|ಆಲೂಗಡ್ಡೆ/i],
] as const;

const followUp = /^(?:it\b|they\b|those\b|yes\b|no\b|same\b|still\b|also\b|what (?:can|should|do) i do\b|how (?:can|should|do) i (?:fix|improve|treat|prevent)\b|the (?:older|lower|newer|upper)\b|क्या कर|वे |यह |ಏನು ಮಾಡ|ಅವು |ಇದು )/i;

function classify(question: string) {
  const words = tokens(question);
  const crop = crops.find(([, expression]) => expression.test(question))?.[0];
  const scores = topicTerms.map(([topic, keywords]) => ({
    topic, score: [...words].filter((word) => keywords.has(word)).length,
  })).sort((a, b) => b.score - a.score);
  return { crop, topic: scores[0]?.score ? scores[0].topic : undefined };
}

export type AdvisoryQuery = {
  text: string;
  latest: string;
  topic?: Topic;
  crop?: string;
  contextUsed: boolean;
};

export function prepareQuery(
  latest: string, earlier: readonly string[] = [], photo = false,
): AdvisoryQuery {
  const current = classify(latest);
  const recent = [...earlier].reverse().map((question) => ({ question, ...classify(question) }));
  // Stop at the latest explicit change of topic. Older turns may belong to a different crop.
  const previous = [];
  for (const candidate of recent) {
    if ((current.topic && candidate.topic && candidate.topic !== current.topic) ||
        (current.crop && candidate.crop && candidate.crop !== current.crop)) break;
    if (candidate.topic || candidate.crop) previous.push(candidate);
  }
  const anchor = previous.find((candidate) => candidate.crop) ?? previous[0];
  const follow = Boolean(anchor && followUp.test(latest) && (!current.crop || !current.topic));
  const continuedPhoto = photo && !current.topic && !current.crop && (followUp.test(latest) || /\b(this|photo|leaf|leaves)\b/i.test(latest));
  const contextUsed = follow || Boolean(continuedPhoto && anchor);
  const observation = anchor && previous[0] !== anchor && previous[0]?.topic === anchor.topic &&
    followUp.test(previous[0].question) ? previous[0].question : undefined;
  return {
    latest,
    text: [latest, ...(contextUsed && anchor ? [observation, anchor.question] : [])].filter(Boolean).join("\n"),
    topic: current.topic ?? (contextUsed ? anchor?.topic : undefined) ?? (photo ? "health" : undefined),
    crop: current.crop ?? (contextUsed ? anchor?.crop : undefined),
    contextUsed,
  };
}
