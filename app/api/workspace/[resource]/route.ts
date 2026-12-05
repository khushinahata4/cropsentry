const endpoints = { GET: ["farms", "session"], POST: ["register", "session", "farms"], DELETE: ["session"], PATCH: ["farms"] };
const noStore = { "cache-control": "no-store" };

async function proxy(request: Request, { params }: RouteContext<"/api/workspace/[resource]">) {
  const { resource } = await params;
  const methods = endpoints[request.method as keyof typeof endpoints];
  if (!methods?.includes(resource)) return Response.json({ error: "Page not found." }, { status: 404, headers: noStore });
  if (request.headers.get("sec-fetch-site") === "cross-site") {
    return Response.json({ error: "Open the CropSentry site directly." }, { status: 403, headers: noStore });
  }

  const backend = process.env.CROPSENTRY_BACKEND_URL?.replace(/\/$/, "");
  if (!backend) return Response.json({ error: "The farm backend is unavailable." }, { status: 503, headers: noStore });

  let body: string | undefined;
  const headers = new Headers();
  const key = process.env.CROPSENTRY_WORKSPACE_PROXY_KEY;
  if (key) headers.set("authorization", `Bearer ${key}`);
  if (request.method === "POST" || request.method === "PATCH") {
    if (!request.headers.get("content-type")?.startsWith("application/json")) {
      return Response.json({ error: "Send a JSON request." }, { status: 415, headers: noStore });
    }
    const reader = request.body?.getReader();
    const bytes: Uint8Array[] = [];
    let length = 0;
    if (reader) {
      for (;;) {
        const chunk = await reader.read();
        if (chunk.done) break;
        length += chunk.value.byteLength;
        if (length > 8192) {
          await reader.cancel();
          return Response.json({ error: "The request is too large." }, { status: 413, headers: noStore });
        }
        bytes.push(chunk.value);
      }
    }
    body = Buffer.concat(bytes).toString("utf8");
    headers.set("content-type", "application/json");
  }
  const cookie = request.headers.get("cookie")?.split(";").map((part) => part.trim())
    .find((part) => part.startsWith("cropsentry_session="));
  if (cookie) headers.set("cookie", cookie);

  try {
    const target = new URL(`${backend}/api/workspace/${resource}`);
    const farm = resource === "farms" ? new URL(request.url).searchParams.get("farm") : null;
    if (farm !== null) target.searchParams.set("farm", farm);
    const response = await fetch(target, {
      method: request.method, headers, body, cache: "no-store", redirect: "error",
      signal: AbortSignal.any([request.signal, AbortSignal.timeout(8000)]),
    });
    if (response.status >= 500) throw new Error("Backend request failed");
    const outgoing = new Headers(noStore);
    const contentType = response.headers.get("content-type");
    if (contentType) outgoing.set("content-type", contentType);
    for (const cookie of response.headers.getSetCookie()) outgoing.append("set-cookie", cookie);
    return new Response(response.body, { status: response.status, headers: outgoing });
  } catch {
    return Response.json({ error: "The farm backend is temporarily unavailable." }, { status: 503, headers: noStore });
  }
}

export { proxy as GET, proxy as POST, proxy as DELETE, proxy as PATCH };
