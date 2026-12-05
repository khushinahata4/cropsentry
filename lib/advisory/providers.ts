import type { ModelOption, RemoteProvider } from "./options.ts";

const providers = {
  groq: {
    url: "https://api.groq.com/openai/v1/chat/completions",
    key: () => process.env.GROQ_API_KEY,
    models: () => process.env.GROQ_MODELS ?? "llama-3.3-70b-versatile",
  },
  gemini: {
    url: "https://generativelanguage.googleapis.com/v1beta/models",
    key: () => process.env.GEMINI_API_KEY,
    models: () => process.env.GEMINI_MODELS ?? "",
  },
} satisfies Record<RemoteProvider, { url: string; key: () => string | undefined; models: () => string }>;

export function configuredModels(): ModelOption[] {
  return (["groq", "gemini"] as const).flatMap((provider) => {
    if (!providers[provider].key()?.trim()) return [];
    const models = providers[provider].models().split(",").map((model) => model.trim());
    return [...new Set(models)].filter((model) => /^[\w./:-]{1,100}$/.test(model))
      .map((model) => {
        const vision = process.env[provider === "groq" ? "GROQ_VISION_MODELS" : "GEMINI_VISION_MODELS"]
          ?.split(",").some((name) => name.trim() === model);
        return vision ? { provider, model, vision: true } : { provider, model };
      });
  });
}

export async function requestAnswer(
  selection: ModelOption & { provider: RemoteProvider },
  system: string,
  prompt: string,
  signal: AbortSignal,
  image?: string,
  review = false,
  outputTokens?: number,
) {
  const provider = providers[selection.provider];
  const mimeType = image?.startsWith("/9j/") ? "image/jpeg" : "image/png";
  if (selection.provider === "gemini") {
    const model = encodeURIComponent(selection.model.replace(/^models\//, ""));
    return fetch(`${provider.url}/${model}:streamGenerateContent?alt=sse`, {
      method: "POST",
      headers: {
        "x-goog-api-key": provider.key() ?? "",
        "content-type": "application/json",
      },
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: system }] },
        contents: [{ role: "user", parts: [
          { text: prompt },
          ...(image ? [{ inlineData: { mimeType, data: image } }] : []),
        ] }],
        generationConfig: {
          temperature: 0.2,
          maxOutputTokens: outputTokens ?? 1400,
          ...(review ? { responseMimeType: "application/json" } : {}),
        },
      }),
      cache: "no-store",
      signal,
    });
  }
  const content = image ? [
    { type: "text", text: prompt },
    { type: "image_url", image_url: { url: `data:${mimeType};base64,${image}` } },
  ] : prompt;
  return fetch(provider.url, {
    method: "POST",
    headers: {
      authorization: `Bearer ${provider.key()}`,
      "content-type": "application/json",
    },
    body: JSON.stringify({
      model: selection.model,
      messages: [{ role: "system", content: system }, { role: "user", content }],
      temperature: 0.2,
      max_tokens: outputTokens ?? 550,
      stream: true,
    }),
    cache: "no-store",
    signal,
  });
}

export function readProviderEvent(line: string, provider: RemoteProvider) {
  if (!line.startsWith("data:")) return;
  const data = line.slice(5).trimStart();
  if (data === "[DONE]") return;
  const event = JSON.parse(data);
  if (event.error) throw new Error("Provider stream error");
  const gemini = event.candidates?.[0];
  const choice = event.choices?.[0];
  const text = provider === "gemini"
    ? gemini?.content?.parts?.map((part: { text?: string; thought?: boolean }) => part.thought ? "" : part.text ?? "").join("")
    : choice?.delta?.content;
  return {
    finished: gemini?.finishReason === "STOP" || choice?.finish_reason === "stop",
    text: typeof text === "string" ? text : "",
  };
}
