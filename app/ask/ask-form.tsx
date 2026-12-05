"use client";

import Link from "next/link";
import Image from "next/image";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { languageCopy } from "./language-copy";
import { encodePhoto, measurements, parseRows } from "./prediction-controls";
import { useChatSpeech } from "./speech";
import { readLines } from "../../lib/advisory/lines";
import { languages, states, maxConversationTurns, maxContextAnswer, type ConversationTurn, type AdvisoryEvent, type Language, type ModelOption, type State } from "../../lib/advisory/options";

const copy = {
  en: {
    title: "Ask CropSentry", intro: "Ask a farming question or share what you’re seeing.",
    state: "State", language: "Answer language", district: "District (optional)", model: "Answer model",
    question: "What would you like help with?", placeholder: "For example, how should I manage water in my paddy field?",
    ask: "Ask CropSentry", pending: "Finding guidance…",
    loading: "Checking available models…", offline: "No answer models are available.",
    unavailable: "The selected model is unavailable. Try another model or try again.",
    rate: "This provider reached its request limit. Choose another model or try again later.",
    invalid: "Check your question and location, then try again.", retry: "Retry with",
    newChat: "New chat", you: "You", demo: "Demo mode · simulated replies", local: "Farm guidance", localNotice: "Farm guidance and photo quality checks are available. Live disease review needs a connected vision model.",
    reply: "Type a follow-up…", conversation: "Conversation", settings: "Chat settings and attachments",
  },
  hi: {
    title: "क्रॉपसेंट्री से पूछें", intro: "खेती का सवाल पूछें या बताएं कि खेत में क्या दिख रहा है।",
    state: "राज्य", language: "जवाब की भाषा", district: "ज़िला (वैकल्पिक)", model: "एआई मॉडल",
    question: "आपको किस बारे में मदद चाहिए?", placeholder: "उदाहरण: धान के खेत में पानी का प्रबंधन कैसे करें?",
    ask: "सवाल पूछें", pending: "जानकारी खोज रहे हैं…",
    loading: "उपलब्ध मॉडल देख रहे हैं…", offline: "अभी कोई एआई मॉडल उपलब्ध नहीं है।",
    unavailable: "चुना हुआ मॉडल उपलब्ध नहीं है। दूसरा मॉडल चुनें या फिर कोशिश करें।",
    rate: "इस सेवा की अनुरोध सीमा पूरी हो गई है। दूसरा मॉडल चुनें या बाद में कोशिश करें।",
    invalid: "सवाल और स्थान की जानकारी जाँचकर फिर कोशिश करें।", retry: "इससे फिर पूछें",
    newChat: "नई बातचीत", you: "आप", demo: "डेमो मोड · नमूना जवाब", local: "खेती की सलाह", localNotice: "खेती की सलाह और फोटो की गुणवत्ता की जाँच उपलब्ध हैं। रोग की लाइव समीक्षा के लिए एआई मॉडल जोड़ें।",
    reply: "अगला सवाल लिखें…", conversation: "बातचीत", settings: "बातचीत की सेटिंग और फ़ाइलें",
  },
  kn: {
    title: "ಕ್ರಾಪ್‌ಸೆಂಟ್ರಿಯನ್ನು ಕೇಳಿ", intro: "ಕೃಷಿ ಪ್ರಶ್ನೆ ಕೇಳಿ ಅಥವಾ ಹೊಲದಲ್ಲಿ ಏನು ಕಾಣುತ್ತಿದೆ ಎಂದು ತಿಳಿಸಿ.",
    state: "ರಾಜ್ಯ", language: "ಉತ್ತರದ ಭಾಷೆ", district: "ಜಿಲ್ಲೆ (ಐಚ್ಛಿಕ)", model: "ಎಐ ಮಾದರಿ",
    question: "ಯಾವ ವಿಷಯದಲ್ಲಿ ನಿಮಗೆ ಸಹಾಯ ಬೇಕು?", placeholder: "ಉದಾಹರಣೆ: ಭತ್ತದ ಗದ್ದೆಯಲ್ಲಿ ನೀರಿನ ನಿರ್ವಹಣೆ ಹೇಗೆ ಮಾಡಬೇಕು?",
    ask: "ಪ್ರಶ್ನೆ ಕೇಳಿ", pending: "ಮಾರ್ಗದರ್ಶನ ಹುಡುಕಲಾಗುತ್ತಿದೆ…",
    loading: "ಲಭ್ಯವಿರುವ ಮಾದರಿಗಳನ್ನು ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ…", offline: "ಯಾವ ಎಐ ಮಾದರಿಯೂ ಲಭ್ಯವಿಲ್ಲ.",
    unavailable: "ಆಯ್ದ ಮಾದರಿ ಲಭ್ಯವಿಲ್ಲ. ಬೇರೆ ಮಾದರಿ ಆರಿಸಿ ಅಥವಾ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    rate: "ಈ ಸೇವೆಯ ಬಳಕೆಯ ಮಿತಿ ತಲುಪಿದೆ. ಬೇರೆ ಮಾದರಿ ಆರಿಸಿ ಅಥವಾ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    invalid: "ಪ್ರಶ್ನೆ ಮತ್ತು ಸ್ಥಳವನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.", retry: "ಇದರೊಂದಿಗೆ ಮತ್ತೆ ಕೇಳಿ",
    newChat: "ಹೊಸ ಸಂಭಾಷಣೆ", you: "ನೀವು", demo: "ಪ್ರಾತ್ಯಕ್ಷಿಕೆ · ಮಾದರಿ ಉತ್ತರಗಳು", local: "ಕೃಷಿ ಮಾರ್ಗದರ್ಶನ", localNotice: "ಕೃಷಿ ಮಾರ್ಗದರ್ಶನ ಮತ್ತು ಚಿತ್ರದ ಗುಣಮಟ್ಟದ ಪರಿಶೀಲನೆ ಲಭ್ಯವಿದೆ. ರೋಗ ಪರಿಶೀಲನೆಗೆ ಎಐ ಮಾದರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    reply: "ಮುಂದಿನ ಪ್ರಶ್ನೆ ಬರೆಯಿರಿ…", conversation: "ಸಂಭಾಷಣೆ", settings: "ಸಂಭಾಷಣೆಯ ಸೆಟ್ಟಿಂಗ್‌ಗಳು ಮತ್ತು ಲಗತ್ತುಗಳು",
  },
};

const predictionCopy = {
  en: {
    mode: "Request type", general: "General guidance", leaf: "Review a leaf photo", soil: "Review a soil forecast",
    photo: "Upload leaf photo", remove: "Remove photo", photoQuestion: "What might be causing the symptoms on this leaf?", actionLabel: "Get practical next steps", actionQuestion: "What can I do today to improve the conditions shown in this photo?", send: "The selected provider will receive this photo for review.",
    photoError: "Choose a JPEG or PNG under 8 MB, at least 96 pixels on each side.",
    inputError: "Add a photo or complete both daily observations for this request.",
    vision: "Choose a model that supports photos.",
    soilHelp: "Bengaluru-area pilot. Enter two consecutive recent dates with ERA5-Land soil moisture and NASA POWER weather values. Set the district to Bengaluru Urban.",
    observation: "Daily observation", date: "Date", reviewing: "Reviewing the inputs and agricultural evidence…",
  },
  hi: {
    mode: "अनुरोध का प्रकार", general: "सामान्य सलाह", leaf: "पत्ती की फोटो की समीक्षा", soil: "मिट्टी की नमी का पूर्वानुमान",
    photo: "पत्ती की फोटो जोड़ें", remove: "फोटो हटाएं", photoQuestion: "इस पत्ती पर दिख रहे लक्षणों का क्या कारण हो सकता है?", actionLabel: "अगले कदम देखें", actionQuestion: "इस फोटो में दिख रही स्थिति को सुधारने के लिए मैं आज क्या कर सकता हूँ?", send: "समीक्षा के लिए फोटो चुनी गई एआई सेवा को भेजी जाएगी।",
    photoError: "8 MB से छोटी JPEG या PNG चुनें। दोनों तरफ़ कम से कम 96 पिक्सेल हों।",
    inputError: "फोटो जोड़ें या दोनों दिनों के विवरण भरें।",
    vision: "फोटो देखने वाला मॉडल चुनें।",
    soilHelp: "बेंगलुरु क्षेत्र का पायलट। हाल की दो लगातार तारीखों के ERA5-Land और NASA POWER के आँकड़े भरें। ज़िला Bengaluru Urban रखें।",
    observation: "दैनिक अवलोकन", date: "तारीख", reviewing: "जानकारी और कृषि स्रोतों की समीक्षा हो रही है…",
  },
  kn: {
    mode: "ವಿನಂತಿಯ ಪ್ರಕಾರ", general: "ಸಾಮಾನ್ಯ ಮಾರ್ಗದರ್ಶನ", leaf: "ಎಲೆಯ ಚಿತ್ರವನ್ನು ಪರಿಶೀಲಿಸಿ", soil: "ಮಣ್ಣಿನ ತೇವಾಂಶದ ಮುನ್ಸೂಚನೆ",
    photo: "ಎಲೆಯ ಚಿತ್ರ ಸೇರಿಸಿ", remove: "ಚಿತ್ರ ತೆಗೆದುಹಾಕಿ", photoQuestion: "ಈ ಎಲೆಯ ಲಕ್ಷಣಗಳಿಗೆ ಏನು ಕಾರಣವಾಗಿರಬಹುದು?", actionLabel: "ಮುಂದಿನ ಕ್ರಮಗಳನ್ನು ನೋಡಿ", actionQuestion: "ಈ ಚಿತ್ರದಲ್ಲಿ ಕಾಣುತ್ತಿರುವ ಸ್ಥಿತಿಯನ್ನು ಸುಧಾರಿಸಲು ನಾನು ಇಂದು ಏನು ಮಾಡಬಹುದು?", send: "ಪರಿಶೀಲನೆಗಾಗಿ ಚಿತ್ರವನ್ನು ಆಯ್ದ ಸೇವೆಗೆ ಕಳುಹಿಸಲಾಗುತ್ತದೆ.",
    photoError: "8 MB ಗಿಂತ ಚಿಕ್ಕದಾದ, ಕನಿಷ್ಠ 96 × 96 ಪಿಕ್ಸೆಲ್‌ಗಳ JPEG ಅಥವಾ PNG ಆಯ್ಕೆಮಾಡಿ.",
    inputError: "ಚಿತ್ರವನ್ನು ಸೇರಿಸಿ ಅಥವಾ ಎರಡೂ ದಿನಗಳ ವಿವರಗಳನ್ನು ತುಂಬಿ.",
    vision: "ಚಿತ್ರವನ್ನು ಪರಿಶೀಲಿಸುವ ಮಾದರಿಯನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
    soilHelp: "ಬೆಂಗಳೂರು ಪ್ರದೇಶದ ಪ್ರಾಯೋಗಿಕ ಸೇವೆ. ಇತ್ತೀಚಿನ ಎರಡು ಸತತ ದಿನಗಳ ERA5-Land ಮತ್ತು NASA POWER ಮೌಲ್ಯಗಳನ್ನು ನಮೂದಿಸಿ. ಜಿಲ್ಲೆಯನ್ನು Bengaluru Urban ಎಂದು ನಮೂದಿಸಿ.",
    observation: "ದೈನಂದಿನ ವೀಕ್ಷಣೆ", date: "ದಿನಾಂಕ", reviewing: "ದತ್ತಾಂಶ ಮತ್ತು ಕೃಷಿ ಮೂಲಗಳನ್ನು ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ…",
  },
};

type ChatTurn = ConversationTurn & {
  language: Language;
  model?: ModelOption;
  token?: string;
  location: string;
};

const field = "mt-2 w-full rounded-xl border border-[#bdcbb9] bg-white px-3 py-2.5 text-sm text-[#183b2a] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#245c3a]";
const secondaryButton = "rounded-lg border border-[#bdcbb9] bg-white px-3 py-2 text-sm font-semibold hover:bg-[#f0f5ee] disabled:opacity-50";
const providerName = { groq: "Groq", gemini: "Gemini", local: "CropSentry" };
const optionId = ({ provider, model }: ModelOption) => `${provider}:${model}`;

export function AskForm({ initialMode = "general" }: { initialMode?: "general" | "soil" }) {
  const [models, setModels] = useState<ModelOption[] | null>(null);
  const [selected, setSelected] = useState("");
  const [state, setState] = useState<State>("Karnataka");
  const [language, setLanguage] = useState<Language>("en");
  const [spokenLanguage, setSpokenLanguage] = useState<Language>();
  const [district, setDistrict] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [translation, setTranslation] = useState<{ language: Language; turns: ConversationTurn[] }>();
  const [translationChoiceMade, setTranslationChoiceMade] = useState(false);
  const [translating, setTranslating] = useState(false);
  const [translationError, setTranslationError] = useState<"translationOffline" | "translationFailed">();
  const translationRequest = useRef<AbortController>(null);
  const translationCache = useRef(new Map<Language, ConversationTurn[]>());
  const sending = useRef(false);
  const threadEnd = useRef<HTMLDivElement>(null);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const speech = useChatSpeech((transcript) => {
    setQuestion((draft) => [draft.trimEnd(), transcript].filter(Boolean).join(" ").slice(0, 800));
  });

  const [mode, setMode] = useState<"general" | "soil" | "leaf">(initialMode);
  const [image, setImage] = useState<{ data: string; name: string }>();
  const [readingPhoto, setReadingPhoto] = useState(false);
  const [photoReviewed, setPhotoReviewed] = useState(false);
  const canSendPhotoOnly = mode === "leaf" && image && !photoReviewed;
  const photoInput = useRef<HTMLInputElement>(null);
  const photoRead = useRef(0);
  const [rows, setRows] = useState(() => [Array<string>(11).fill(""), Array<string>(11).fill("")]);
  const location = state + ":" + district.trim().toLowerCase();
  const last = turns.at(-1);
  const context = last?.location === location ? last : undefined;
  const history = context ? turns.slice(-maxConversationTurns)
    .filter((turn) => turn.location === location)
    .map(({ question, answer }) => ({ question, answer: answer.slice(0, maxContextAnswer) })) : [];
  const t = copy[language];
  const l = languageCopy[language];
  const predictionText = predictionCopy[language];
  const current = models?.find((option) => optionId(option) === selected);
  const translationModel = current?.provider !== "local" && current ? current : models?.find(({ provider }) => provider !== "local");
  const alternate = models?.find((option) => option.provider !== current?.provider && (mode !== "leaf" || option.vision));
  const errorText = error === "provider_limit" ? t.rate : error === "invalid_request" ? t.invalid :
    error === "vision_required" ? predictionText.vision : error === "image_invalid" ? predictionText.photoError :
    error === "missing_inputs" ? predictionText.inputError : t.unavailable;

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/advisory", { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error("Model lookup failed");
        const { models }: { models: ModelOption[] } = await response.json();
        setModels(models);
        setSelected(models.length ? optionId(models[0]) : "");
      })
      .catch(() => {
        if (!controller.signal.aborted) setModels([]);
      });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    if (pending || turns.length) threadEnd.current?.scrollIntoView({ block: "nearest" });
  }, [pending, turns.length]);

  useEffect(() => () => translationRequest.current?.abort(), []);

  function removePhoto() {
    photoRead.current++;
    setReadingPhoto(false);
    setImage(undefined);
    setPhotoReviewed(false);
    if (photoInput.current) photoInput.current.value = "";
    if (mode === "leaf") setMode("general");
  }

  async function attachPhoto(file: File) {
    const version = ++photoRead.current;
    setImage(undefined);
    setPhotoReviewed(false);
    setError("");
    setReadingPhoto(true);
    try {
      const data = await encodePhoto(file);
      if (version !== photoRead.current) return;
      setImage({ data, name: file.name });
      setMode("leaf");
      const visionModel = current?.vision ? current : models?.find((option) => option.vision);
      if (visionModel) setSelected(optionId(visionModel));
      else if (current?.provider !== "local") setError("vision_required");
    } catch {
      if (version === photoRead.current) setError("image_invalid");
    } finally {
      if (version === photoRead.current) setReadingPhoto(false);
    }
  }

  function resetChat() {
    speech.clearSpeech();
    translationCache.current.clear();
    setTranslation(undefined);
    setTranslationChoiceMade(false);
    setTranslationError(undefined);
    setTurns([]);
    setQuestion("");
    setError("");
    setAnswer("");
    removePhoto();
    setMode("general");
    setRows([Array<string>(11).fill(""), Array<string>(11).fill("")]);
  }

  async function translate(target: Language) {
    if (sending.current || translationRequest.current || speech.listening) return;
    setTranslationError(undefined);
    if (!translationModel) {
      setTranslationError("translationOffline");
      return;
    }
    speech.clearSpeech();
    const controller = new AbortController();
    translationRequest.current = controller;
    setTranslating(true);
    const translated = [...(translationCache.current.get(target) ?? [])];
    try {
      for (const { question, answer } of turns.slice(translated.length)) {
        const response = await fetch("/api/advisory/translate", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ ...translationModel, question, answer, language: target }),
          signal: AbortSignal.any([controller.signal, AbortSignal.timeout(27_000)]),
        });
        if (!response.ok) throw new Error("Translation failed");
        translated.push(await response.json());
        translationCache.current.set(target, translated);
      }
      setTranslation({ language: target, turns: translated });
      setTranslationChoiceMade(true);
      setLanguage(target);
    } catch {
      if (!controller.signal.aborted) setTranslationError("translationFailed");
    } finally {
      translationRequest.current = null;
      setTranslating(false);
    }
  }

  async function ask(selection = current, draft = question) {
    const message = draft.trim() || (canSendPhotoOnly ? predictionText.photoQuestion : "");
    if (sending.current || translationRequest.current || speech.listening || readingPhoto || !selection || message.length < 3) return;
    const observations = mode === "soil" ? parseRows(rows) : undefined;
    if ((mode === "leaf" && !image) || (mode === "soil" && !observations)) {
      setError("missing_inputs");
      return;
    }
    if (mode === "leaf" && !selection.vision && selection.provider !== "local") {
      setError("vision_required");
      return;
    }
    const predictionInput = mode === "leaf" ? { kind: "leaf", image: image?.data } :
      observations ? { kind: "soil", observations } : undefined;
    speech.clearSpeech();
    setSelected(optionId(selection));
    setAnswer("");
    sending.current = true;
    setError("");
    setPending(true);
    try {
      const response = await fetch("/api/advisory", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          ...selection, question: message, state, district, language, predictionInput,
          history, predictionToken: context?.token,
        }),
        signal: AbortSignal.timeout(42_000),
      });
      if (!response.ok) {
        const problem = await response.json().catch(() => ({}));
        setError(problem.error ?? "provider_unavailable");
        return;
      }
      if (!response.body) throw new Error("Missing answer stream");
      let complete = false;
      let body = "";
      for await (const line of readLines(response.body)) {
        if (!line) continue;
        const event: AdvisoryEvent = JSON.parse(line);
        if (event.type === "delta") {
          body += event.text;
          setAnswer(body);
        } else if (event.type === "done") {
          if (mode === "leaf") setPhotoReviewed(true);
          setTurns((items) => [...items, {
            question: message, answer: body, language,
            model: event.generated ? selection : undefined, token: event.predictionToken, location,
          }]);
          setQuestion("");
          setAnswer("");
          complete = true;
        } else {
          setError(event.code);
          setAnswer("");
          return;
        }
      }
      if (!complete) throw new Error("Incomplete answer");
    } catch {
      setAnswer("");
      setError("provider_unavailable");
    } finally {
      sending.current = false;
      setPending(false);
    }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void ask();
  }

  return (
    <main lang={language} className="min-h-screen bg-[#f6f8f1] text-[#183b2a]">
      <header className="border-b border-[#dde7d7] bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-5 py-4">
          <Link href="/" className="text-lg font-bold tracking-tight">CropSentry</Link>
          <label className="flex items-center gap-3 text-sm font-medium">
            <span className="sr-only sm:not-sr-only">{t.language}</span>
            <select value={language} onChange={(event) => setLanguage(event.target.value as Language)}
              disabled={pending || translating} className="rounded-lg border border-[#bdcbb9] bg-white px-3 py-2">
              {Object.entries(languages).map(([code, option]) => <option key={code} value={code}>{option.label}</option>)}
            </select>
          </label>
        </div>
      </header>

      <div className="mx-auto max-w-3xl px-5 py-10 sm:py-14">
        <h1 className="text-4xl font-semibold tracking-tight sm:text-5xl">{t.title}</h1>
        <p className="mt-3 text-[#3f5f4b]">{t.intro}</p>
        {current?.provider === "local" && <p className="mt-2 text-sm text-[#3f5f4b]">{t.localNotice}</p>}
        {models?.some(({ model }) => model.endsWith("-test-model")) && (
          <p className="mt-2 text-sm font-medium text-[#3f5f4b]">{t.demo}</p>
        )}
        {(turns.length > 0 || pending) && (
          <section aria-label={t.conversation} className="mt-8 space-y-5">
            <button type="button" onClick={resetChat} disabled={pending || translating}
              className="rounded-lg border border-[#bdcbb9] bg-white px-3 py-2 text-sm font-medium">{t.newChat}</button>
            {turns.map((turn, index) => {
              const translated = translation?.turns[index];
              const visible = translated && translation ? { ...turn, ...translated, language: translation.language } : turn;
              return <ConversationMessage key={index} turn={visible} audio={
                <button type="button" disabled={speech.listening || translating}
                  onClick={() => speech.speak(index, visible.answer, visible.language)} className={secondaryButton}>
                  {languageCopy[visible.language][speech.speaking === index ? "stopAudio" : "listen"]}
                </button>
              } audioError={speech.speechError === "voiceUnavailable" && speech.failedPlayback === index} />;
            })}
            {pending && <ConversationMessage turn={{
              question: question.trim() || predictionText.photoQuestion, answer, language, model: current, location,
            }} pending />}
            {!!turns.length && (
              <section aria-label={l.translationChoices} className="rounded-2xl border border-[#c8dbc7] bg-[#edf5ea] p-4 sm:px-6">
                {!translationChoiceMade && <p className="font-medium">{l.translationPrompt}</p>}
                {translationChoiceMade && <p className="text-sm font-medium">{l.translationChoices}</p>}
                <div className="mt-3 flex flex-wrap gap-2">
                  {Object.entries(languages).map(([code, option]) => (
                    <button type="button" key={code} lang={code} aria-pressed={translation?.language === code}
                      disabled={pending || translating || speech.listening} onClick={() => void translate(code as Language)}
                      className={secondaryButton + " aria-pressed:border-[#245c3a] aria-pressed:bg-[#dcebd9]"}>
                      {option.label}
                    </button>
                  ))}
                  {(!translationChoiceMade || translation) && (
                    <button type="button" disabled={translating} onClick={() => {
                      speech.clearSpeech();
                      setTranslation(undefined);
                      setTranslationChoiceMade(true);
                      setTranslationError(undefined);
                    }} className="px-2 py-2 text-sm font-semibold underline underline-offset-4 disabled:opacity-50">
                      {translation ? l.showOriginal : l.original}
                    </button>
                  )}
                </div>
                {translating && <p role="status" className="mt-2 text-sm">{l.translating}</p>}
                {translationError && <p role="alert" className="mt-2 text-sm">{l[translationError]}</p>}
              </section>
            )}
            <div ref={threadEnd} />
          </section>
        )}

        <form onSubmit={submit} className="mt-8 rounded-2xl border border-[#d8e3d3] bg-white p-5 sm:p-7">
          <fieldset disabled={pending || translating} className="space-y-5">
            <details open={initialMode === "soil"} className="rounded-xl border border-[#d8e3d3] p-3">
              <summary className="cursor-pointer text-sm font-semibold">{t.settings}</summary>
              <div className="mt-4 space-y-4">
                <div className="grid gap-4 sm:grid-cols-2">
                  <label className="text-sm font-semibold">
                    {t.state}
                    <select value={state} onChange={(event) => setState(event.target.value as State)} className={field}>
                      {states.map((item) => <option key={item}>{item}</option>)}
                    </select>
                  </label>
                  <label className="text-sm font-semibold">
                    {t.district}
                    <input value={district} onChange={(event) => setDistrict(event.target.value)} maxLength={80} className={field} />
                  </label>
                </div>
                <label className="block text-sm font-semibold">
                  {t.model}
                  <select value={selected} onChange={(event) => setSelected(event.target.value)} disabled={!models?.length} className={field}>
                    {!models?.length && <option value="">{models ? t.offline : t.loading}</option>}
                    {models?.map((item) => (
                      <option key={optionId(item)} value={optionId(item)}>{item.provider === "local" ? t.local : `${providerName[item.provider]} · ${item.model}`}</option>
                    ))}
                  </select>
                </label>
                <label className="block text-sm font-semibold">
                  {predictionText.mode}
                  <select value={mode} onChange={(event) => setMode(event.target.value as typeof mode)} className={field}>
                    <option value="general">{predictionText.general}</option>
                    <option value="leaf">{predictionText.leaf}</option>
                    <option value="soil">{predictionText.soil}</option>
                  </select>
                </label>
                {mode === "soil" && (
                  <div>
                    <p className="text-sm">{predictionText.soilHelp}</p>
                    {rows.map((row, day) => (
                      <fieldset key={day} className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3">
                        <legend className="text-sm font-semibold">{predictionText.observation} {day + 1}</legend>
                        {[predictionText.date, ...measurements].map((label, index) => (
                          <label key={label} className="text-xs font-medium">
                            {label}
                            <input type={index ? "number" : "date"} step={index ? "any" : undefined}
                              value={row[index]} className={field}
                              onChange={(event) => setRows((current) => current.map((items, rowIndex) =>
                                rowIndex === day ? items.map((value, column) => column === index ? event.target.value : value) : items))} />
                          </label>
                        ))}
                      </fieldset>
                    ))}
                  </div>
                )}
              </div>
            </details>
            <label className="block text-sm font-semibold">
              {t.question}
              <textarea value={question} onChange={(event) => setQuestion(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                    event.preventDefault();
                    void ask();
                  }
                }}
                placeholder={context ? t.reply : t.placeholder} minLength={3} maxLength={800}
                required={!canSendPhotoOnly} rows={4} className={field} />
            </label>
            <div className="flex flex-wrap items-center gap-2">
              <button type="button" aria-pressed={speech.listening} onClick={() => speech.dictate(spokenLanguage ?? language)}
                className={secondaryButton + " aria-pressed:border-[#245c3a] aria-pressed:bg-[#e2eddf]"}>
                {speech.listening ? l.stopMic : l.mic}
              </button>
              <select aria-label={l.micLanguage} value={spokenLanguage ?? language} disabled={speech.listening}
                onChange={(event) => setSpokenLanguage(event.target.value as Language)}
                className="rounded-lg border border-[#bdcbb9] bg-white px-3 py-2 text-sm">
                {Object.entries(languages).map(([code, option]) => <option key={code} value={code} lang={code}>{option.label}</option>)}
              </select>
            </div>
            {speech.listening && <p role="status" className="text-sm text-[#3f5f4b]">{l.listening}</p>}
            {speech.speechError && speech.speechError !== "voiceUnavailable" && (
              <p role="alert" className="text-sm text-[#583900]">{l[speech.speechError]}</p>
            )}
            <div className="flex flex-wrap items-center gap-3">
              <input ref={photoInput} type="file" accept="image/jpeg,image/png" hidden
                aria-label={predictionText.photo} onChange={(event) => {
                  const file = event.currentTarget.files?.[0];
                  if (file) void attachPhoto(file);
                  event.currentTarget.value = "";
                }} />
              <button type="button" onClick={() => photoInput.current?.click()}
                className="rounded-xl border border-[#bdcbb9] px-4 py-3 text-sm font-semibold">
                {predictionText.photo}
              </button>
              <button disabled={!current || readingPhoto || speech.listening || (question.trim().length < 3 && !canSendPhotoOnly)}
                className="rounded-xl bg-[#245c3a] px-5 py-3 text-sm font-semibold text-white hover:bg-[#19482d] disabled:opacity-50">
                {pending ? (mode === "general" ? t.pending : predictionText.reviewing) : t.ask}
              </button>
            </div>
            {image && mode === "leaf" && (
              <div className="flex items-start gap-3 text-sm">
                <Image unoptimized src={`data:image/jpeg;base64,${image.data}`} alt="" width={64} height={64}
                  className="size-16 shrink-0 rounded-lg object-cover" />
                <div className="min-w-0">
                  <p className="break-all font-medium">{image.name}</p>
                  <p>{current?.provider === "local" ? t.localNotice : predictionText.send}</p>
                  <div className="mt-2 flex flex-wrap gap-x-3 gap-y-2">
                    <button type="button" onClick={removePhoto} className="underline">{predictionText.remove}</button>
                    {photoReviewed && current?.vision && context?.question !== predictionText.actionQuestion && (
                      <button type="button" onClick={() => {
                        setQuestion(predictionText.actionQuestion);
                        void ask(current, predictionText.actionQuestion);
                      }} className="font-semibold text-[#245c3a] underline">{predictionText.actionLabel}</button>
                    )}
                  </div>
                </div>
              </div>
            )}
          </fieldset>
          <p className="sr-only" role="status">{pending ? t.pending : ""}</p>
        </form>

        {error && (
          <div role="alert" className="mt-5 rounded-xl border border-[#ebcc9e] bg-[#fff7e8] p-4 text-[#583900]">
            <p>{errorText}</p>
            {alternate && ["provider_limit", "provider_unavailable", "model_unavailable", "vision_required"].includes(error) && (
              <button type="button" onClick={() => void ask(alternate)} className="mt-2 font-semibold underline">
                {t.retry} {providerName[alternate.provider]}
              </button>
            )}
          </div>
        )}
      </div>
    </main>
  );
}

function ConversationMessage({ turn, pending = false, audio, audioError }: {
  turn: ChatTurn; pending?: boolean; audio?: React.ReactNode; audioError?: boolean;
}) {
  const t = copy[turn.language];
  return (
    <article lang={turn.language} className="space-y-3">
      <div className="ml-auto w-fit max-w-[90%] rounded-2xl bg-[#e2eddf] px-4 py-3">
        <p className="text-xs font-semibold">{t.you}</p>
        <p className="mt-1 whitespace-pre-wrap break-words">{turn.question}</p>
      </div>
      <div aria-busy={pending} className="rounded-2xl border border-[#d8e3d3] bg-white p-4 sm:p-6">
        <h2 className="font-semibold">CropSentry</h2>
        {turn.model && <p className="mt-1 break-words text-xs text-[#3f5f4b]">{providerName[turn.model.provider]} · {turn.model.model}</p>}
        <p className="mt-3 whitespace-pre-wrap break-words leading-relaxed">{turn.answer || t.pending}</p>
        {audio && <div className="mt-4">{audio}</div>}
        {audioError && <p role="alert" className="mt-2 text-sm text-[#583900]">{languageCopy[turn.language].voiceUnavailable}</p>}
      </div>
    </article>
  );
}
