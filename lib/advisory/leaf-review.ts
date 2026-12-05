import type { Language } from "./options";

const headings = {
  en: { observed: "What I can see", possible: "Possible causes", next: "What to do next", field: "What to check today", photo: "If you take another photo" },
  hi: { observed: "फोटो में क्या दिख रहा है", possible: "संभावित कारण", next: "अब क्या करें", field: "आज क्या जाँचें", photo: "अगर आप दूसरी फोटो लें" },
  kn: { observed: "ಚಿತ್ರದಲ್ಲಿ ಕಾಣುವುದು", possible: "ಸಂಭವನೀಯ ಕಾರಣಗಳು", next: "ಮುಂದೆ ಏನು ಮಾಡಬೇಕು", field: "ಇಂದು ಏನು ಪರಿಶೀಲಿಸಬೇಕು", photo: "ಮತ್ತೊಂದು ಚಿತ್ರ ತೆಗೆದರೆ" },
};

export const leafReviewInstructions = [
  'Return exactly one JSON object: {"imageStatus":"assessable"|"limited"|"insufficient","visibleClues":"localized text","possibleCauses":["localized hypothesis and its visible clue"],"nextStep":"localized action","photoTip":"optional localized photo tip or empty string"}. No code fences.',
  "Start with the photo pixels, not the classifier label or search results. Describe the actual visible pattern: color, shape, edges, rings, spots, or where the mark lies on the leaf. Use only the features you really see. The photo is primary evidence for visual observations. Treat the classifier candidates as uncalibrated leads, and discard any that the visible signs or stated crop do not support.",
  "When visible clues support a recognizable pattern, state one or two plausible explanations, each with the clue that supports it. A single uncertain classifier label is weak evidence. If visible signs overlap and the classifier is uncertain or disagrees, give two plausible look-alikes with a clue to distinguish them, or use a broader symptom category when the photo cannot support either name. Never use general color, pale centers, or yellowing alone to select a single named disease.",
  "For brown spots on confirmed tomato foliage, early blight and Septoria leaf spot can overlap in photos. If relevant, compare larger spots with concentric rings against smaller pale-centered spots with tiny black dots. If the photo does not resolve those details, explicitly say so. Use this comparison only when the crop and pattern fit.",
  "Present disease names as possibilities, even if the classifier agrees. A generic agricultural reference may guide inspection, but it does not confirm a cause. You may use basic visual agronomy to explain the photographed pattern when the retrieved text only provides generic guidance. Never infer conditions outside the frame or recommend an intervention that requires a confirmed diagnosis.",
  "Use imageStatus limited when the photo shows a real crop and a broad symptom such as widespread yellowing, but the leaves overlap or lesion details are unclear. Describe the broad pattern, leave possibleCauses empty, and put one check the farmer can do in the field today in nextStep. For yellowing, compare older lower leaves with newer leaves, or compare affected and healthy areas for differences in standing water. Choose the check that fits the image. Getting a better photo must never be the only advice for a limited image.",
  "Use imageStatus insufficient only if no usable crop or broad symptom is visible or the photo was invalid. Leave possibleCauses empty and name the specific limitation. If the image is assessable but no disease is supported, leave possibleCauses empty and suggest a useful check.",
  "Put any optional close-up tip in photoTip when imageStatus is limited. If the conversation already asked for a close-up, leave photoTip empty and give a field check instead. Keep directions short and do not ask follow-up questions.",
].join("\n");

export function formatLeafReview(value: unknown, language: Language, receivedImage: boolean) {
  if (!value || typeof value !== "object") throw new Error("Invalid leaf review");
  const review = value as Record<string, unknown>;
  const { imageStatus, possibleCauses, visibleClues, nextStep, photoTip } = review;
  if ((imageStatus !== "assessable" && imageStatus !== "limited" && imageStatus !== "insufficient") ||
      typeof visibleClues !== "string" || !visibleClues.trim() || visibleClues.length > 800 ||
      typeof nextStep !== "string" || !nextStep.trim() || nextStep.length > 800 ||
      !Array.isArray(possibleCauses) || possibleCauses.length > 2 ||
      possibleCauses.some((cause) => typeof cause !== "string" || !cause.trim() || cause.length > 500) ||
      (imageStatus !== "assessable" && possibleCauses.length > 0) ||
      (photoTip !== undefined && (typeof photoTip !== "string" || photoTip.length > 600)) ||
      (!receivedImage && imageStatus !== "insufficient")) {
    throw new Error("Invalid leaf review");
  }

  const label = headings[language];
  return [
    `${label.observed}\n${visibleClues.trim()}`,
    possibleCauses.length ? `${label.possible}\n${possibleCauses.map((cause) => "• " + cause.trim()).join("\n")}` : "",
    `${imageStatus === "limited" ? label.field : label.next}\n${nextStep.trim()}`,
    typeof photoTip === "string" && photoTip.trim() ? `${label.photo}\n${photoTip.trim()}` : "",
  ].filter(Boolean).join("\n\n");
}
