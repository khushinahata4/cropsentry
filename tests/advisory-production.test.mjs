import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { after, before, test } from "node:test";
import { languages, states } from "../lib/advisory/options.ts";

const port = process.env.ADVISORY_TEST_PORT ?? "3718";
const origin = `http://127.0.0.1:${port}`;
const inferenceUrl = process.env.ADVISORY_TEST_INFERENCE_URL;
let server;

before(async () => {
  server = spawn(process.execPath, [
    "--require", "./tests/advisory-upstream.cjs", "./node_modules/next/dist/bin/next",
    "start", "--hostname", "127.0.0.1", "--port", port,
  ], {
    env: {
      ...process.env,
      GROQ_API_KEY: "test-groq", GROQ_MODELS: "groq-test-model",
      GEMINI_API_KEY: "test-gemini", GEMINI_MODELS: "gemini-test-model",
      GROQ_VISION_MODELS: "", GEMINI_VISION_MODELS: "gemini-test-model",
      ADVISORY_INFERENCE_URL: inferenceUrl ?? "",
      ADVISORY_INFERENCE_KEY: process.env.ADVISORY_INFERENCE_KEY ?? "",
      DATABASE_URL: "postgresql://test:test@test.neon.tech/db?sslmode=require",
      ADVISORY_EMBEDDING_MODEL: "test-embedding", NEXT_TELEMETRY_DISABLED: "1",
    },
    stdio: "inherit",
  });
  for (let attempt = 0; attempt < 60; attempt++) {
    if (server.exitCode !== null) throw new Error("Test server exited early");
    try {
      const response = await fetch(origin + "/api/advisory");
      if (response.ok) {
        const { models } = await response.json();
        assert.equal(models[0]?.model, "groq-test-model");
        return;
      }
    } catch (error) {
      if (error.code === "ERR_ASSERTION") throw error;
    }
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error("Test server did not start");
});

after(async () => {
  if (!server || server.exitCode !== null || server.signalCode !== null) return;
  const exit = once(server, "exit");
  server.kill("SIGTERM");
  await exit;
});

function ask(input = {}) {
  return fetch(origin + "/api/advisory", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      question: "How can I manage water for paddy?", language: "en",
      state: "Karnataka", provider: "groq", model: "groq-test-model", ...input,
    }),
  });
}

async function readEvents(response) {
  assert.equal(response.status, 200);
  assert.match(response.headers.get("content-type"), /x-ndjson/);
  return (await response.text()).trim().split("\n").map((line) => JSON.parse(line));
}

test("production app serves the advisory page and public model metadata", async () => {
  const [page, models] = await Promise.all([fetch(origin + "/ask"), fetch(origin + "/api/advisory")]);
  assert.equal(page.status, 200);
  assert.match(await page.text(), /Ask CropSentry/);
  assert.deepEqual(await models.json(), { models: [
    { provider: "groq", model: "groq-test-model" },
    { provider: "gemini", model: "gemini-test-model", vision: true },
  ] });
});

test("both providers stream and ground responses across the state and language options", async () => {
  const questions = { en: "Water for paddy?", hi: "धान में सिंचाई कैसे करें?", kn: "ಭತ್ತಕ್ಕೆ ನೀರು ಹೇಗೆ ಕೊಡಬೇಕು?" };
  const expected = { en: /Rice/, hi: /धान/, kn: /ಭತ್ತ/ };
  for (const state of states) {
    await Promise.all(Object.keys(languages).flatMap((language) =>
      ["groq", "gemini"].map(async (provider) => {
        const events = await readEvents(await ask({
          model: provider + "-test-model", provider, state, language, question: questions[language],
        }));
        assert.match(events[0].text, expected[language]);
        assert.equal(events.at(-1).type, "done");
        assert.equal("sources" in events.at(-1), false);
        assert.doesNotMatch(events.map((event) => event.text ?? "").join(""), /\[\d+\]/);
      }),
    ));
  }
});

test("validates client input and enabled models", async () => {
  assert.equal((await ask({ state: "California" })).status, 400);
  assert.equal((await ask({ question: "a".repeat(37_000) })).status, 413);
  assert.equal((await ask({ model: "unlisted-model" })).status, 503);
});

test("abstains in the requested language when evidence is missing", async () => {
  const events = await readEvents(await ask({ question: "What is the fastest train?", language: "kn" }));
  assert.match(events[0].text, /ಮಾರ್ಗದರ್ಶನ/);
  assert.equal(events.at(-1).generated, false);
});

test("reports provider limits and incomplete or invalid citations", async () => {
  assert.equal((await ask({ question: "paddy quota" })).status, 429);
  assert.equal((await ask({ question: "paddy explode" })).status, 503);
  const partial = await readEvents(await ask({ question: "paddy partial" }));
  assert.equal(partial.at(-1).type, "error");
  const unknown = await readEvents(await ask({ question: "paddy unknown-citation" }));
  assert.equal(unknown.at(-1).type, "error");
});

test("retrieves matching local vector evidence and preserves the state boundary", async () => {
  const local = await readEvents(await ask({ question: "semantictest", state: "Karnataka" }));
  assert.match(local[0].text, /Local Karnataka guidance/);
  const elsewhere = await readEvents(await ask({ question: "semantictest", state: "Punjab" }));
  assert.equal(elsewhere.at(-1).generated, false);
  assert.equal("sources" in elsewhere.at(-1), false);
});

const probeImage = "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAIAAABMXPacAAABMElEQVR4nO3RMQ0AIADAMMACclCGe2T0YFWwZHPfM+IsHfC7BmANwBqANQBrANYArAFYA7AGYA3AGoA1AGsA1gCsAVgDsAZgDcAagDUAawDWAKwBWAOwBmANwBqANQBrANYArAFYA7AGYA3AGoA1AGsA1gCsAVgDsAZgDcAagDUAawDWAKwBWAOwBmANwBqANQBrANYArAFYA7AGYA3AGoA1AGsA1gCsAVgDsAZgDcAagDUAawDWAKwBWAOwBmANwBqANQBrANYArAFYA7AGYA3AGoA1AGsA1gCsAVgDsAZgDcAagDUAawDWAKwBWAOwBmANwBqANQBrANYArAFYA7AGYA3AGoA1AGsA1gCsAVgDsAZgDcAagDUAawDWAKwBWAOwBmANwBqANQBrANYA7AGwtAHHmvQ/cQAAAABJRU5ErkJggg==";

function soilInput() {
  const clock = new Intl.DateTimeFormat("sv-SE", { timeZone: "Asia/Kolkata", dateStyle: "short" });
  const inputs = [2, 1].map((offset) => ({
    date: clock.format(Date.now() - offset * 86400_000),
    surface: .28, shallow: .30, middle: .30, deep: .32,
    meanTemp: 25, maxTemp: 30, minTemp: 20, humidity: 65, wind: 2, rain: 1,
  }));
  return { kind: "soil", observations: inputs };
}

test("actual random forests feed the review and the next turn reuses the sealed result", { skip: !inferenceUrl }, async () => {
  const params = {
    question: "review-soil", district: "Bengaluru Urban", predictionInput: soilInput(),
  };
  const initial = await readEvents(await ask(params));
  assert.deepEqual(initial.map(({ type }) => type), ["delta", "done"]);
  assert.match(initial[0].text, /^Reviewed area estimate: 0\.\d+ m³\/m³\.$/);
  const predictionToken = initial.at(-1).predictionToken;
  assert.ok(predictionToken);
  const followUp = await readEvents(await ask({ ...params, previousQuestion: params.question, predictionToken }));
  assert.equal(followUp.at(-1).predictionToken, predictionToken);
  const newLocation = await readEvents(await ask({
    ...params, question: "review-fallback", state: "Punjab", predictionToken,
  }));
  assert.match(newLocation[0].text, /cannot forecast/);
  assert.equal(newLocation.at(-1).predictionToken, undefined);
});

test("actual MobileNetV2 candidates and the photo reach vision review before any answer is rendered", { skip: !inferenceUrl }, async () => {
  const predictionInput = { kind: "leaf", image: probeImage };
  assert.equal((await ask({ predictionInput })).status, 422);
  const events = await readEvents(await ask({
    predictionInput, question: "review-leaf", provider: "gemini", model: "gemini-test-model",
  }));
  assert.deepEqual(events.map(({ type }) => type), ["delta", "done"]);
  assert.match(events[0].text, /What I can see\nThis image is a uniform green area/);
  assert.match(events[0].text, /What to do next\nTake a focused close-up/);
  assert.doesNotMatch(events[0].text, /Possible causes/);
  assert.ok(events.at(-1).predictionToken);
});

test("conversation answers yellow-leaf questions and carries both sides of the previous turn", async () => {
  const question = "Why are my rice plants' leaves turning yellow?";
  const first = await readEvents(await ask({ question }));
  const text = (events) => events.map((event) => event.text ?? "").join("");
  const answer = text(first);
  assert.match(answer, /older lower leaves/);
  assert.equal("sources" in first.at(-1), false);
  const second = await readEvents(await ask({
    question: "The older ones first.",
    history: [{ question, answer }],
  }));
  assert.match(second[0].text, /older rice leaves/);
  assert.match(text(second), /patchy or widespread/);
  const third = await readEvents(await ask({
    question: "it is patchy",
    history: [{ question, answer }, { question: "The older ones first.", answer: text(second) }],
  }));
  assert.match(text(third), /compare plants inside a yellow patch/);
  assert.doesNotMatch(text(third), /patchy or widespread|\[\d+\]/);
  assert.equal((await ask({ history: Array(5).fill({ question, answer }) })).status, 400);
});


test("a photo follow-up asking what to do leads with actions instead of repeating the diagnosis", { skip: !inferenceUrl }, async () => {
  const events = await readEvents(await ask({
    provider: "gemini", model: "gemini-test-model", predictionInput: { kind: "leaf", image: probeImage },
    question: "what can i do to improve the conditions",
    history: [{
      question: "What might be causing these rice leaf streaks?",
      answer: "Bacterial leaf blight and narrow brown leaf spot are possibilities.",
    }],
  }));
  assert.deepEqual(events.map(({ type }) => type), ["delta", "done"]);
  assert.match(events[0].text, /^What to do now\n• Hold off on extra urea/);
  assert.match(events[0].text, /What depends on the cause/);
  assert.doesNotMatch(events[0].text, /What I can see|Possible causes/);
});
