"use client";

import { useEffect, useRef, useState } from "react";
import { languages, type Language } from "../../lib/advisory/options";

type Recognition = {
  lang: string;
  onresult: ((event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start(): void;
  stop(): void;
  abort(): void;
};

type SpeechWindow = Window & {
  SpeechRecognition?: new () => Recognition;
  webkitSpeechRecognition?: new () => Recognition;
};

type SpeechError = "microphoneUnsupported" | "microphoneDenied" | "dictationFailed" | "voiceUnavailable";

export function useChatSpeech(append: (transcript: string) => void) {
  const recognition = useRef<Recognition>(null);
  const utterance = useRef<SpeechSynthesisUtterance>(null);
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState<number>();
  const [failedPlayback, setFailedPlayback] = useState<number>();
  const [speechError, setSpeechError] = useState<SpeechError>();

  useEffect(() => () => {
    const session = recognition.current;
    recognition.current = null;
    session?.abort();
    if (utterance.current) {
      utterance.current = null;
      window.speechSynthesis.cancel();
    }
  }, []);

  function stopSpeaking() {
    if (utterance.current) {
      utterance.current = null;
      window.speechSynthesis.cancel();
    }
    setSpeaking(undefined);
  }

  function clearSpeech() {
    const session = recognition.current;
    recognition.current = null;
    session?.abort();
    setListening(false);
    stopSpeaking();
    setSpeechError(undefined);
  }

  function dictate(language: Language) {
    if (recognition.current) {
      recognition.current.stop();
      return;
    }
    stopSpeaking();
    setSpeechError(undefined);
    const browser = window as SpeechWindow;
    const SpeechRecognition = browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setSpeechError("microphoneUnsupported");
      return;
    }

    const session = new SpeechRecognition();
    recognition.current = session;
    session.lang = languages[language].locale;
    session.onresult = (event) => {
      if (recognition.current !== session) return;
      const transcript = Array.from(event.results, (result) => result[0]?.transcript).filter(Boolean).join(" ").trim();
      if (transcript) append(transcript);
    };
    session.onerror = ({ error }) => {
      if (recognition.current !== session) return;
      recognition.current = null;
      setListening(false);
      setSpeechError(error === "not-allowed" || error === "service-not-allowed" ? "microphoneDenied" : "dictationFailed");
    };
    session.onend = () => {
      if (recognition.current !== session) return;
      recognition.current = null;
      setListening(false);
    };
    try {
      session.start();
      setListening(true);
    } catch {
      recognition.current = null;
      setSpeechError("dictationFailed");
    }
  }

  function speak(index: number, text: string, language: Language) {
    stopSpeaking();
    setSpeechError(undefined);
    if (speaking === index) return;

    function fail() {
      utterance.current = null;
      setSpeaking(undefined);
      setFailedPlayback(index);
      setSpeechError("voiceUnavailable");
    }

    const synth = window.speechSynthesis;
    if (!synth || !window.SpeechSynthesisUtterance) {
      fail();
      return;
    }
    const locale = languages[language].locale;
    const voices = synth.getVoices();
    const voice = voices.find((item) => item.lang.toLowerCase() === locale.toLowerCase()) ??
      voices.find((item) => item.lang.toLowerCase().split(/[-_]/)[0] === language);
    if (voices.length && !voice) {
      fail();
      return;
    }

    // Short utterances keep longer replies playable on browsers that stop long speech.
    const chunks = text.match(/.{1,220}(?=\s|$)|\S+/gu) ?? [];
    const play = (part: number) => {
      const phrase = chunks[part]?.trim();
      if (!phrase) {
        utterance.current = null;
        setSpeaking(undefined);
        return;
      }
      const next = new SpeechSynthesisUtterance(phrase);
      utterance.current = next;
      next.lang = locale;
      if (voice) next.voice = voice;
      next.onend = () => {
        if (utterance.current === next) play(part + 1);
      };
      next.onerror = () => {
        if (utterance.current !== next) return;
        fail();
      };
      try {
        synth.speak(next);
      } catch {
        fail();
      }
    };
    setSpeaking(index);
    play(0);
  }

  return { listening, speaking, speechError, failedPlayback, clearSpeech, dictate, speak };
}
