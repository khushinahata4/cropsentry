import type { Language } from "./options";

const managementRequest = /\b(?:what (?:can|should|do) i do|what to do|how (?:can|should|do) i (?:improve|treat|control|manage|fix|prevent|reduce|stop|help)|how to (?:improve|treat|control|manage|fix|prevent|reduce|stop)|improve (?:the )?(?:conditions|crop|plant|field)|(?:give|need|want|suggest|recommend) (?:me )?(?:a )?(?:solution|treatment|remedy|steps|precautions)|what (?:treatment|remedy|measures|precautions)|solution|remedy|treatment|spray)\b|क्या करूँ|क्या करूं|क्या करना|क्या करें|क्या कर सकता|उपाय|इलाज|कैसे सुधार|कैसे रोक|ಏನು ಮಾಡ|ಏನು ಕ್ರಮ|ಪರಿಹಾರ|ಚಿಕಿತ್ಸೆ|ಹೇಗೆ ಸುಧಾರ|ಹೇಗೆ ತಡೆ/iu;

export function requestsManagement(question: string) {
  return managementRequest.test(question.normalize("NFKC"));
}

export const directManagementInstructions = [
  "The farmer is asking what to do. Lead with two or three concrete actions they can take today. Do not repeat the previous photo assessment. An observation or monitoring step may supplement these actions but must not be the entire answer.",
  "Start with steps that are reasonable across plausible causes. Explain which additional change depends on diagnosis or crop stage. If there is an actionable low-risk field decision, say it plainly rather than ending with a question or only referring the farmer elsewhere. Never guess a product, treatment rate or dosage.",
  "If rice and bacterial leaf blight versus narrow brown leaf spot are plausible, keep the advice conditional. Avoid adding extra urea or other nitrogen solely in response to the streaks; follow the locally recommended nutrient plan. Maintain stage-appropriate water management and avoid abrupt changes, particularly around flowering. Limit unnecessary movement through wet affected plants. A fungal treatment does not address a bacterial cause; a photo alone does not justify a spray. If affected areas are spreading or the upper leaves near the panicle are becoming affected, request local confirmation promptly. Use only the points that match this farmer's case.",
].join("\n");

export const photoManagementInstructions = [
  'Return exactly one JSON object: {"actionsNow":["localized practical action"],"dependsOnCause":"localized conditional guidance","whenToGetHelp":"localized escalation trigger or empty string"}. No code fences.',
  "Use the photo and classifier to check context internally, and treat the earlier hypotheses as tentative. Do not restate a visual-findings or possible-causes section. Give two or three short actionable steps for today, followed by one brief explanation of any decision that depends on the cause. If the crop or photo cannot be assessed, keep actions general and do not guess a crop or diagnosis.",
  directManagementInstructions,
].join("\n");

const headings = {
  en: { now: "What to do now", conditional: "What depends on the cause", help: "When to get local help" },
  hi: { now: "अभी क्या करें", conditional: "कारण के अनुसार क्या बदलेगा", help: "स्थानीय मदद कब लें" },
  kn: { now: "ಈಗ ಏನು ಮಾಡಬೇಕು", conditional: "ಕಾರಣಕ್ಕೆ ಅನುಗುಣವಾಗಿ ಏನು ಬದಲಾಗುತ್ತದೆ", help: "ಯಾವಾಗ ಸ್ಥಳೀಯ ಸಹಾಯ ಪಡೆಯಬೇಕು" },
};

export function formatManagementReview(value: unknown, language: Language) {
  if (!value || typeof value !== "object") throw new Error("Invalid management review");
  const { actionsNow, dependsOnCause, whenToGetHelp } = value as Record<string, unknown>;
  if (!Array.isArray(actionsNow) || actionsNow.length < 2 || actionsNow.length > 3 ||
      actionsNow.some((action) => typeof action !== "string" || !action.trim() || action.length > 600) ||
      typeof dependsOnCause !== "string" || !dependsOnCause.trim() || dependsOnCause.length > 800 ||
      typeof whenToGetHelp !== "string" || whenToGetHelp.length > 600) {
    throw new Error("Invalid management review");
  }
  const label = headings[language];
  return [
    `${label.now}\n${actionsNow.map((action) => "• " + action.trim()).join("\n")}`,
    `${label.conditional}\n${dependsOnCause.trim()}`,
    whenToGetHelp.trim() ? `${label.help}\n${whenToGetHelp.trim()}` : "",
  ].filter(Boolean).join("\n\n");
}
