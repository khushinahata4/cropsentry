import type { PredictionInput } from "./prediction-input";

export const states = [
  "Karnataka", "Maharashtra", "Punjab", "Uttar Pradesh", "Tamil Nadu",
  "Andhra Pradesh", "Odisha", "Gujarat", "West Bengal", "Rajasthan", "Assam",
] as const;

export const languages = {
  en: { label: "English", name: "English", locale: "en-IN" },
  hi: { label: "हिन्दी", name: "Hindi in Devanagari", locale: "hi-IN" },
  kn: { label: "ಕನ್ನಡ", name: "Kannada in Kannada script", locale: "kn-IN" },
} as const;

export type State = (typeof states)[number];
export type Language = keyof typeof languages;
export type RemoteProvider = "groq" | "gemini";
export type Provider = RemoteProvider | "local";
export type ModelOption = { provider: Provider; model: string; vision?: true };
export type Source = { id: string; title: string; publisher: string; url: string; scope: string };
export type ConversationTurn = { question: string; answer: string };
export const maxConversationTurns = 4;
export const maxContextAnswer = 1200;

export type AdvisoryInput = ModelOption & {
  state: State;
  language: Language;
  question: string;
  district?: string;
  previousQuestion?: string;
  history?: ConversationTurn[];
  predictionInput?: PredictionInput;
  predictionToken?: string;
};
export type AdvisoryEvent =
  | { type: "delta"; text: string }
  | { type: "done"; generated: boolean; predictionToken?: string }
  | { type: "error"; code: string };
