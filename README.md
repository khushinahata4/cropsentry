This is a [Next.js](https://nextjs.org) project bootstrapped with [`create-next-app`](https://nextjs.org/docs/app/api-reference/cli/create-next-app).

## Getting Started

First, run the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
# or
bun dev
```

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

You can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.

## Ask CropSentry

Visit `/ask` to ask a question, pick one of 11 states and choose English,
Hindi or Kannada. Groq and Gemini share the same retrieval layer. The
first enabled Groq model is the default. Gemini is the default when only
Gemini is enabled. A provider change applies to the next question.

Use **Speak your question** to dictate an editable draft and **Read aloud**
to hear a reply. Speech support and available voices depend on the browser
and device. After the first reply, CropSentry offers to translate the
questions and answers into English, Hindi or Kannada. Translation uses the
configured answer provider and keeps the original conversation available.

### Local development and verification

Use Node.js 22 or newer and run `npm ci`. Set the server-side variables
listed in [.env.example](.env.example) in `.env.local`. Use the model IDs
available for each provider key. Set `GEMINI_MODELS` explicitly. Run
`npm run dev`. The GET handler at `/api/advisory` lists enabled model IDs.

Run `npm run lint`, `npm run build`, then `npm run test:advisory`.
The tests start the production server on loopback and simulate provider
streams. They exercise routing and streaming with both providers across
all three languages and all 11 state inputs. Live answer quality and
latency require separate checks with real keys and reviewed sources.

### Knowledge base

The starter knowledge base has separate passages for crop symptoms, water
management, soil nutrients, weather, and schemes. CropSentry filters these
by topic, crop and applicability, then combines weighted keyword matches
with Gemini embeddings. The bundled semantic index runs within the app and
does not need PostgreSQL. If embeddings are unavailable, keyword retrieval
remains active. The current model for the bundled index is
`gemini-embedding-001`. Regenerate it after editing the bundled guidance with
`node --env-file=.env.local scripts/index-bundled-advisories.mts`. The state picker has
all 11 choices. Local recommendations require reviewed local evidence,
which still needs to be collected and indexed.

For hybrid retrieval, create a Neon PostgreSQL database with pgvector,
set `DATABASE_URL`, a compatible 768-dimensional Gemini embedding
model ID in `ADVISORY_EMBEDDING_MODEL`, and an embedding key. For local
CLI runs, load those variables into the process using a secure mechanism,
for example `node --env-file=.env.local scripts/index-advisories.mts reviewed-advisories.json`.
You can also run `npm run index:advisories -- reviewed-advisories.json`
with the same variables already present. The import creates the table
and upserts the starter and reviewed passages. Identical records skip
re-embedding. Removing an outdated advisory requires explicitly retiring
its database row.

Submit a JSON array of passage objects. Each needs a unique lowercase
`id`, `title`, `publisher`, trusted HTTPS `url`, `scope`, multilingual
`keywords`, and a brief, reviewed `text` excerpt or summary. Set `states`
to an array of the state names shown in the UI for local guidance. Leave
it out only for national or general material. Record the source date,
district and applicable season or crop stage in the excerpt or scope.
Review source licenses before importing excerpts.

Requests use a bounded vector lookup and fall back to the starter
keyword index if the embedding or database request fails. Tune
`ADVISORY_MIN_SIMILARITY` against a reviewed question set. When vector
retrieval is enabled, the question is sent to the configured Gemini
embedding service even when Groq generates the reply. Avoid testing with
personal data and establish appropriate provider terms before public use.

### Vercel production

Use the **Next.js** framework preset at the repository root. The frontend
and streaming advisory endpoint run together on Vercel. The two Python
services run separately behind HTTPS.

| Component | Required configuration |
| --- | --- |
| Farm workspace | Build with `docker build -f backend/Dockerfile .`. Mount a persistent volume at `/data` that the container's `workspace` user can write to. Set distinct long random `CROPSENTRY_SESSION_SECRET` and `CROPSENTRY_WORKSPACE_PROXY_KEY` values. |
| ML inference | Build with `docker build -f inference/Dockerfile .`. Set `ADVISORY_INFERENCE_KEY` and deploy with enough memory to load both saved models. |
| Vercel Production | Set `CROPSENTRY_BACKEND_URL` and `ADVISORY_INFERENCE_URL` to the Python service HTTPS URLs. Set the matching proxy and inference keys, and configure `GEMINI_API_KEY`, `GEMINI_MODELS`, and `GEMINI_VISION_MODELS`. Use `gemini-3.5-flash-lite` if enabled on your account. |

Check `GET /health` on each Python service. The farm image serves only the
workspace API and requires the shared proxy secret. It ships with an empty
database. If you need preview data in production, migrate it separately
through a controlled, authorized export. The Cloud Gemini secret is scoped
to that environment. Enter your key separately in Vercel's Production
environment settings.

Before opening public traffic, verify sign-up, login, farm creation and
editing, and a live photo review from the Vercel URL. Configure rate limits
on the sign-up, login, and advisory endpoints. Use deployment protection for
pre-launch review.

### Prediction-first review

Ask CropSentry supports general questions, leaf photo reviews, and soil
forecast reviews. The Crop Intelligence page opens the soil review form.
Use **Upload leaf photo** next to the message box. Sending a photo
without a message uses a localized question about possible causes.
The chat keeps retrieved evidence and citation checks server-side.
For photo reviews, the browser resizes and re-encodes the photo and the
advisory sends those same image bytes to MobileNetV2 and to the chosen
vision-capable LLM. The review is validated before its answer is shown.
Set `GROQ_VISION_MODELS` or `GEMINI_VISION_MODELS` to the enabled model
IDs that accept image input. Verify availability with your provider keys.

Soil review is a **Bengaluru-area pilot**. It requires ERA5-Land soil
data and NASA POWER weather for the two days ending yesterday in India.
Users enter those observations manually. The result describes the grid
cell and targets the next day after the most recent observation. It is
unsuitable for automatic field-level irrigation decisions. The LLM reviews
the dates, applicability, and question. The API inserts an approved
soil forecast value itself. Unavailable and uncertain predictions go to
the LLM with their limitations for sourced guidance or clarification.
The MobileNetV2 score gate is a conservative heuristic, pending field
validation on photos from the intended crops and states.

The conversation displays previous questions and replies. Each follow-up
sends up to four recent turns for the same location and can reuse a
prediction for five minutes when its attachment and observations match.
The browser holds the transcript, image, and encrypted reuse token in
memory. Use **New chat** to clear the conversation. General questions go
through the text advisory flow. The local demo labels simulated replies.
Add a real Groq or Gemini key to enable live model replies.

To run the inference service locally, create a Python 3.12 virtual
environment, then install `inference/requirements.txt`. Give both the
Next.js app and Python the same high-entropy `ADVISORY_INFERENCE_KEY`.
Run the following from the repository root with that variable in the
process environment:

```bash
python -m gunicorn --bind 127.0.0.1:8084 --workers 1 --threads 2 inference.app:app
```

Configure `ADVISORY_INFERENCE_URL=http://127.0.0.1:8084` in the local
Next.js environment. In production, build the Python image using
`docker build -f inference/Dockerfile .` and deploy it separately behind
HTTPS. Set its URL and the shared secret in Vercel. `GET /health` checks
the Python process. Confirm model readiness with both prediction paths
before opening traffic. For integration tests with live Python weights
and simulated LLM review, set `ADVISORY_TEST_INFERENCE_URL` and
`ADVISORY_INFERENCE_KEY` before running `npm run test:advisory`.

### Farm workspace

Sign-up, sign-in, farm creation, and the dashboard use the Flask workspace
API and SQLite. Set a strong, stable `CROPSENTRY_SESSION_SECRET` for the
Flask process. Start Flask on a private listener from the repository root:

```bash
.venv/bin/python -m gunicorn --chdir backend --bind 127.0.0.1:5000 app:app
```

Set `CROPSENTRY_BACKEND_URL=http://127.0.0.1:5000` for Next.js. The browser
uses the same-origin Next.js routes. Leave secure cookies enabled for
HTTPS previews. The preview session uses a partitioned HttpOnly cookie
so an embedded browser can retain it across workspace navigation. For direct HTTP development, set `CROPSENTRY_COOKIE_SECURE=0`
on Flask if needed. Flask uses `backend/cropsentry.db` by default.
`CROPSENTRY_DB_PATH` can point to a persistent mounted volume or a separate
test database. The existing legacy Flask routes should remain private.
