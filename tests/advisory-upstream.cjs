const originalFetch = globalThis.fetch;

globalThis.fetch = async function mockUpstream(input, init) {
  const url = new URL(typeof input === "string" ? input : input.url ?? input.href);
  if (url.hostname === "api.neon.tech") {
    const { params, query } = JSON.parse(init.body);
    if (!query.includes("ANY(states)") || params[2] !== "Karnataka") {
      return Response.json({ fields: [], rows: [] });
    }
    const passage = {
      id: "test-local",
      title: "Test local advisory",
      publisher: "Test fixture",
      scope: "Karnataka",
      url: "https://example.com/fixture",
      states: ["Karnataka"],
      keywords: "semantictest",
      text: "Local evidence fixture for Karnataka.",
    };
    return Response.json({
      fields: [{ name: "passage", dataTypeID: 3802 }, { name: "distance", dataTypeID: 701 }],
      rows: [[JSON.stringify(passage), "0.1"]],
    });
  }
  if (!["api.groq.com", "generativelanguage.googleapis.com"].includes(url.hostname)) {
    return originalFetch(input, init);
  }

  const body = JSON.parse(init.body);
  if (url.pathname.endsWith(":embedContent")) {
    const text = body.content.parts[0].text;
    return text.includes("semantictest")
      ? Response.json({ embedding: { values: Array.from({ length: 768 }, () => 0.01) } })
      : new Response(null, { status: 429 });
  }
  const headers = new Headers(init.headers);
  const groq = url.hostname === "api.groq.com";
  if ((groq ? headers.get("authorization") : headers.get("x-goog-api-key")) !== (groq ? "Bearer test-groq" : "test-gemini")) {
    return new Response(null, { status: 401 });
  }
  if (groq ? body.model !== "groq-test-model" || !body.stream
           : url.pathname !== "/v1beta/models/gemini-test-model:streamGenerateContent" || url.searchParams.get("alt") !== "sse") {
    return new Response(null, { status: 422 });
  }
  const system = groq ? body.messages[0].content : body.systemInstruction.parts[0].text;
  const content = groq ? body.messages[1].content : body.contents[0].parts.map((part) => part.inlineData
    ? { type: "image_url", image_url: { url: `data:${part.inlineData.mimeType};base64,${part.inlineData.data}` } }
    : { type: "text", text: part.text });
  const prompt = JSON.parse(Array.isArray(content) ? content[0].text : content);
  if (prompt.question.includes("quota") && groq) return new Response(null, { status: 429 });
  if (prompt.question.includes("explode")) return Response.error();
  const reviewing = system.includes("Return exactly one JSON object");
  if (!reviewing && !prompt.evidence?.length) return new Response(null, { status: 422 });

  let response = system.includes("Kannada script") ? "ಭತ್ತಕ್ಕೆ ನೀರಿನ ಮಾರ್ಗದರ್ಶನ [1]"
    : system.includes("Devanagari") ? "धान के लिए सिंचाई मार्गदर्शन [1]"
    : "Rice water management guidance [1]";
  const extension = prompt.evidence.find(({ text }) => text.includes("A yellow patch is a pattern to inspect")) ??
    prompt.evidence.find(({ text }) => text.includes("A single symptom can have multiple causes"));
  const yellowLeaves = /yellow|पीले|पीला|ಹಳದಿ/i.test(prompt.question);
  const discussedYellowLeaves = prompt.conversation?.some(({ question }) => /yellow|पीले|पीला|ಹಳದಿ/i.test(question));
  if (extension && (yellowLeaves || discussedYellowLeaves)) {
    const citation = `[${extension.citation}]`;
    const patchy = /patchy|patches|धब्बों में|जगह-जगह|ತೇಪೆ|ಕೆಲವೆಡೆ/.test(prompt.question.toLowerCase());
    const older = /older|lower|पुरानी|ಕೆಳಗಿನ|ಹಳೆಯ/.test(prompt.question.toLowerCase());
    const knownPatch = patchy || prompt.conversation?.some(({ question }) => /patchy|patches/i.test(question));
    const knownAge = older || prompt.conversation?.some(({ question }) => /older|lower/i.test(question));
    if (discussedYellowLeaves && (patchy || (older && knownPatch))) {
      response = system.includes("Kannada script")
        ? `ಹಳದಿ ಕಾಣುವ ಭಾಗದ ಎಲೆಗಳನ್ನು ಪಕ್ಕದ ಹಸಿರು ಎಲೆಗಳೊಂದಿಗೆ ಹೋಲಿಸಿ. ನೀರಿನ ಆಳದಲ್ಲಿ ವ್ಯತ್ಯಾಸವಿದೆಯೇ ಅಥವಾ ಎಲೆಗಳಲ್ಲಿ ಕಲೆಗಳಿವೆಯೇ ನೋಡಿ.${citation} ಹಳದಿ ಭಾಗಗಳು ಗದ್ದೆಯ ತಗ್ಗು ಪ್ರದೇಶಗಳಲ್ಲಿವೆಯೇ?`
        : system.includes("Devanagari")
          ? `पीले हिस्से की पत्तियों की तुलना पास की हरी पत्तियों से करें। देखें कि पानी की गहराई अलग है या पत्तियों पर धब्बे हैं।${citation} क्या पीले हिस्से खेत के निचले भागों में हैं?`
          : `Since the yellowing is patchy, compare plants inside a yellow patch with healthy plants just outside it. Check for a difference in water depth or visible spots on the leaves. Those clues help narrow what to investigate.${citation} ${knownAge ? "Are the yellow patches mostly in low spots or scattered across the field?" : "Are the yellow patches mostly in low spots or elsewhere?"}`;
    } else response = system.includes("Kannada script")
      ? `ಎಲೆಗಳು ಹಳದಿಯಾಗಲು ಹಲವು ಕಾರಣಗಳಿರಬಹುದು. ಹಳದಿ ಬಣ್ಣ ಒಂದೇ ಭಾಗದಲ್ಲಿದೆಯೇ ಅಥವಾ ಗದ್ದೆಯಾದ್ಯಂತ ಹರಡಿದೆಯೇ ಎಂದು ನೋಡಿ. ${citation} ಹಳೆಯ ಎಲೆಗಳಲ್ಲಿ ಮೊದಲು ಕಾಣಿಸಿಕೊಂಡಿತೇ?`
      : system.includes("Devanagari")
        ? `पत्तियाँ कई कारणों से पीली पड़ सकती हैं। देखें कि पीलापन कुछ हिस्सों में है या पूरे खेत में। ${citation} क्या पीलापन पहले पुरानी पत्तियों में दिखा?`
        : discussedYellowLeaves && /older|lower/i.test(prompt.question)
          ? `Yellowing that starts on older rice leaves is a useful clue. Check whether it appears in patches or across the field, and note when you last irrigated or fertilized. A local KVK can review those details with a leaf sample. ${citation} Is the yellowing patchy or widespread?`
          : `Yellowing on rice leaves can have several causes. Check whether it is patchy or spread across the field, and note any spots, recent irrigation changes, or fertilizer applications. ${citation} Are the older lower leaves turning yellow first, or the newer leaves?`;
  } else if (!/\b(rice|paddy|quota|partial|unknown-citation|semantictest)\b|धान|ಭತ್ತ/.test(prompt.question)) {
    response = system.includes("Kannada script") ? "ಯಾವ ಬೆಳೆ ಮತ್ತು ಯಾವ ಸಮಸ್ಯೆಯ ಬಗ್ಗೆ ಕೇಳುತ್ತಿದ್ದೀರಿ?"
      : system.includes("Devanagari") ? "कृपया फसल का नाम और समस्या बताएं।"
      : "Tell me which crop you are growing and what you are seeing in the field.";
  }
  let reviewed;
  if (reviewing) {
    if (system.includes('"actionsNow"')) {
      if (prompt.prediction?.kind !== "leaf" || !prompt.conversation?.at(-1)?.answer.includes("narrow brown leaf spot") ||
          !Array.isArray(content) || !content.some((part) => part.type === "image_url")) {
        return new Response(null, { status: 422 });
      }
      reviewed = {
        actionsNow: ["Hold off on extra urea solely because of the streaks.", "Keep irrigation appropriate for the crop stage."],
        dependsOnCause: "A fungal treatment will not address a bacterial disease.",
        whenToGetHelp: "Contact your local KVK if the streaks spread to the upper leaves.",
      };
    } else if (prompt.question.includes("review-soil")) {
      if (prompt.prediction?.kind !== "soil" || !Number.isFinite(prompt.prediction.moisture)) {
        return new Response(null, { status: 422 });
      }
      reviewed = { decision: "consistent", answer: "Reviewed area estimate: {{soil_moisture}}." };
    } else if (prompt.question.includes("review-leaf")) {
      if (prompt.prediction?.kind !== "leaf" || !prompt.prediction.candidates.length ||
          !/^data:image\/(?:png;base64,iVBORw0KGgo|jpeg;base64,\/9j\/)/.test(content[1]?.image_url?.url ?? "")) {
        return new Response(null, { status: 422 });
      }
      reviewed = {
        imageStatus: "insufficient", visibleClues: "This image is a uniform green area with no discernible leaf.",
        possibleCauses: [], nextStep: "Take a focused close-up of the affected leaf in daylight.",
      };
    } else if (prompt.question.includes("review-fallback")) {
      if (prompt.predictionUnavailable !== "outside_soil_coverage") return new Response(null, { status: 422 });
      reviewed = { decision: "insufficient", answer: "I cannot forecast soil moisture for this location." };
    } else if (Array.isArray(content) && content.some((part) => part.type === "image_url")) {
      const answer = system.includes("Kannada script")
        ? "ಚಿತ್ರವನ್ನು ಸ್ವೀಕರಿಸಲಾಗಿದೆ. ಈ ಪ್ರಾತ್ಯಕ್ಷಿಕೆಯಲ್ಲಿ ಕಾಯಿಲೆಯನ್ನು ಖಚಿತಪಡಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. ನೇರ ಚಿತ್ರ ಪರಿಶೀಲನೆಗಾಗಿ ಎಐ ಸೇವೆಯನ್ನು ಸಂಪರ್ಕಿಸಬೇಕು."
        : system.includes("Devanagari")
          ? "फोटो मिल गई। यह डेमो बीमारी की पुष्टि नहीं कर सकता। फोटो की असली समीक्षा के लिए एआई सेवा जोड़नी होगी।"
          : "Photo received. This demo cannot review the visible symptoms for a disease. Connect a live vision model to assess possible causes.";
      reviewed = { imageStatus: "insufficient", visibleClues: answer, possibleCauses: [],
        nextStep: "Include the edge of an affected leaf and its visible markings in the photo." };
    } else {
      reviewed = { decision: "insufficient", answer: "Please share more details about the crop." };
    }
  }
  if (prompt.question === "semantictest" && prompt.evidence[0]?.scope === "Karnataka") {
    response = "Local Karnataka guidance [1]";
  }
  const abbreviated = prompt.question.includes("partial");
  const unknownCitation = prompt.question.includes("unknown-citation");
  const chunk = (data) => "data: " + JSON.stringify(groq ? { choices: [data] } : {
    candidates: [{
      content: { parts: data.delta.content ? [{ text: data.delta.content }] : [] },
      finishReason: data.finish_reason === "stop" ? "STOP" : data.finish_reason ? "MAX_TOKENS" : undefined,
    }],
  }) + "\r\n\r\n";
  const text = unknownCitation ? "Incorrect citation [42]" : reviewed ? JSON.stringify(reviewed) : response;
  const marker = text.indexOf("[");
  const fragments = !reviewed && marker >= 0 ? [text.slice(0, marker + 1), text.slice(marker + 1)] : [text];
  const payload = fragments.map((content) => chunk({ delta: { content } })).join("") +
    chunk({ delta: {}, finish_reason: abbreviated ? "length" : "stop" }) + "data: [DONE]\r\n\r\n";
  const bytes = new TextEncoder().encode(payload);

  return new Response(new ReadableStream({
    start(controller) {
      for (let i = 0; i < bytes.length; i += 5) controller.enqueue(bytes.slice(i, i + 5));
      controller.close();
    },
  }), { headers: { "content-type": "text/event-stream" } });
};
