import type { AdvisoryInput, Language, ModelOption } from "./options.ts";
import type { PhotoQuality } from "./inference";
import type { Passage } from "./knowledge.ts";

export const localModel = { provider: "local", model: "farm-guidance" } as const satisfies ModelOption;

const replies = {
  en: {
    low: "If the yellow patches are in low spots, compare how long water stands there with the rest of the field. Check where water enters and drains. That pattern can help decide whether to investigate uneven drainage before changing how you treat the whole field.",
    dark: "The photo is too dark to see leaf details clearly. Take a focused close-up in indirect daylight.",
    bright: "The photo is too bright to see leaf details clearly. Retake it without flash in indirect daylight.",
    low_detail: "The photo has very little visible detail. Fill the frame with an affected leaf and tap the leaf to focus.",
    invalid: "I could not read the photo. Try uploading a new JPEG or PNG.",
    photo: "Live disease review is unavailable. Use these checks to narrow down what to investigate.",
    forecast: "A reviewed forecast needs a connected model. For an irrigation decision today, check moisture in the root zone and look for standing water or wilting before changing your schedule.",
    patches: "Compare plants inside a yellow patch with green plants just outside it. Check whether the patch sits in a low spot with standing water, and look closely for spots or insects on the affected leaves.",
    older: "Since older leaves yellowed first, compare a few affected and unaffected plants. Check whether the yellowing is uniform across each older leaf or starts at the tip, and note recent changes in water or fertiliser.",
    symptoms: "Compare an affected plant with a healthy one nearby. Note which leaves changed first and look for distinct spots, insect damage, or standing water. Hold off on choosing a treatment until you know more about the cause.",
    rice: "Check the growth stage and whether you can control irrigation. Avoid letting rice dry out around flowering. For established irrigated lowland rice, alternating wetter and drier periods may be an option where irrigation can be controlled.",
    soil: "Use a recent soil test or Soil Health Card before choosing a fertiliser rate. Compare results from the affected area with a healthy area if you can, and use the recommendations for the crop you’re growing.",
    weather: "Use the latest district forecast before deciding when to sow or harvest. If you share your district and crop stage, I can help you work through what to check in the forecast.",
    scheme: "Use the official PM-KISAN portal to check registration, payment status, and e-KYC. Your local agriculture office can help confirm eligibility. Keep Aadhaar details, OTPs, and bank details out of the chat.",
    clarify: "Tell me the crop, its growth stage, and what changed. For a health problem, say which part of the plant is affected and when you first noticed it.",
  },
  hi: {
    low: "अगर पीले हिस्से निचली जगहों में हैं, तो देखें कि वहाँ पानी बाकी खेत की तुलना में कितनी देर जमा रहता है। पानी आने और निकलने की जगहें जाँचें। पूरे खेत का उपचार बदलने से पहले इससे जल निकासी की समस्या की जाँच में मदद मिलेगी।",
    dark: "फोटो बहुत अँधेरी है। हल्की प्राकृतिक रोशनी में पत्ती की साफ़ नज़दीकी फोटो लें।",
    bright: "फोटो में रोशनी बहुत तेज़ है। बिना फ्लैश के हल्की प्राकृतिक रोशनी में दोबारा खींचें।",
    low_detail: "फोटो में पत्ती का विवरण साफ़ दिखाई नहीं दे रहा। पत्ती को फ़्रेम में भरें और उस पर टैप करके फ़ोकस करें।",
    invalid: "फोटो पढ़ी नहीं जा सकी। नई JPEG या PNG फोटो जोड़ें।",
    photo: "फोटो की लाइव रोग समीक्षा उपलब्ध नहीं है। कारण समझने के लिए नीचे दी गई जाँचें करें।",
    forecast: "समीक्षित पूर्वानुमान के लिए एआई मॉडल जोड़ना होगा। आज सिंचाई तय करने से पहले जड़ों के पास की नमी, जमा पानी और मुरझाए पौधे देखें।",
    patches: "पीले हिस्से के पौधों की तुलना पास के हरे पौधों से करें। देखें कि पीला हिस्सा किसी निचली जगह में है जहाँ पानी जमा है, और पत्तियों पर धब्बे या कीड़े देखें।",
    older: "पुरानी पत्तियाँ पहले पीली हुई हैं, इसलिए प्रभावित और स्वस्थ पौधों की तुलना करें। देखें कि पूरी पुरानी पत्ती पीली है या पीलापन सिरे से शुरू होता है। हाल में पानी या खाद में हुए बदलाव भी ध्यान में रखें।",
    symptoms: "प्रभावित पौधे की तुलना पास के स्वस्थ पौधे से करें। देखें कि कौन-सी पत्तियाँ पहले बदलीं और क्या धब्बे, कीड़ों का नुकसान या जमा पानी दिखता है। कारण स्पष्ट होने से पहले उपचार चुनने से बचें।",
    rice: "धान की अवस्था और सिंचाई पर अपना नियंत्रण देखें। फूल आते समय खेत सूखने से बचाएँ। जहाँ सिंचाई नियंत्रित हो, वहाँ जमे हुए सिंचित धान में बारी-बारी से गीली और कम गीली अवधि पर विचार किया जा सकता है।",
    soil: "खाद की मात्रा तय करने से पहले हाल की मिट्टी जाँच या मृदा स्वास्थ्य कार्ड देखें। संभव हो तो प्रभावित और स्वस्थ हिस्सों की मिट्टी की तुलना करें और अपनी फसल की सिफारिश देखें।",
    weather: "बुवाई या कटाई का समय तय करने से पहले अपने ज़िले का नया मौसम पूर्वानुमान देखें। ज़िला और फसल की अवस्था बताने पर मैं बता सकता हूँ कि उसमें क्या देखें।",
    scheme: "पंजीकरण, भुगतान की स्थिति और ई-केवाईसी के लिए आधिकारिक पीएम-किसान पोर्टल देखें। पात्रता के लिए स्थानीय कृषि कार्यालय से संपर्क करें। चैट में आधार, ओटीपी या बैंक की जानकारी साझा न करें।",
    clarify: "फसल का नाम, उसकी अवस्था और क्या बदलाव दिख रहा है, बताएं। पौधे की समस्या है तो प्रभावित हिस्सा और लक्षण कब शुरू हुए, यह भी बताएं।",
  },
  kn: {
    low: "ಹಳದಿಯಾದ ಭಾಗಗಳು ತಗ್ಗಿನಲ್ಲಿದ್ದರೆ, ಉಳಿದ ಗದ್ದೆಗೆ ಹೋಲಿಸಿ ಅಲ್ಲಿ ನೀರು ಎಷ್ಟು ಹೊತ್ತು ನಿಲ್ಲುತ್ತದೆ ಎಂದು ನೋಡಿ. ನೀರು ಬರುವ ಮತ್ತು ಹೊರಹೋಗುವ ದಾರಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ. ಇಡೀ ಗದ್ದೆಗೆ ಕ್ರಮ ಬದಲಿಸುವ ಮೊದಲು ನೀರು ಸರಿಯಾಗಿ ಹರಿಯುತ್ತಿದೆಯೇ ಎಂದು ತಿಳಿಯಲು ಇದು ಸಹಾಯ ಮಾಡುತ್ತದೆ.",
    dark: "ಚಿತ್ರ ಕತ್ತಲಾಗಿದೆ. ಎಲೆ ಸ್ಪಷ್ಟವಾಗಿ ಕಾಣುವಂತೆ ಮೃದುವಾದ ಹಗಲಿನ ಬೆಳಕಿನಲ್ಲಿ ಹತ್ತಿರದಿಂದ ಚಿತ್ರ ತೆಗೆಯಿರಿ.",
    bright: "ಚಿತ್ರದಲ್ಲಿ ಬೆಳಕು ತುಂಬಾ ಹೆಚ್ಚಾಗಿದೆ. ಫ್ಲ್ಯಾಶ್ ಬಳಸದೆ ಮೃದುವಾದ ಹಗಲಿನ ಬೆಳಕಿನಲ್ಲಿ ಮತ್ತೆ ಚಿತ್ರ ತೆಗೆಯಿರಿ.",
    low_detail: "ಚಿತ್ರದಲ್ಲಿ ಎಲೆಯ ವಿವರಗಳು ಸ್ಪಷ್ಟವಾಗಿಲ್ಲ. ಬಾಧಿತ ಎಲೆಯನ್ನು ಚಿತ್ರದಲ್ಲಿ ತುಂಬಿಸಿ ಅದರ ಮೇಲೆ ತಟ್ಟಿ ಫೋಕಸ್ ಮಾಡಿ.",
    invalid: "ಚಿತ್ರವನ್ನು ಓದಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಹೊಸ JPEG ಅಥವಾ PNG ಚಿತ್ರ ಸೇರಿಸಿ.",
    photo: "ಚಿತ್ರದಿಂದ ಕಾಯಿಲೆ ಪರಿಶೀಲಿಸುವ ಸೇವೆ ಈಗ ಲಭ್ಯವಿಲ್ಲ. ಕಾರಣಗಳನ್ನು ಗುರುತಿಸಲು ಕೆಳಗಿನ ಪರಿಶೀಲನೆಗಳನ್ನು ಮಾಡಿ.",
    forecast: "ಪರಿಶೀಲಿಸಿದ ಮುನ್ಸೂಚನೆಗೆ ಎಐ ಮಾದರಿಯನ್ನು ಸಂಪರ್ಕಿಸಬೇಕು. ಇಂದು ನೀರಾವರಿ ನಿರ್ಧಾರಕ್ಕೆ ಮೊದಲು ಬೇರುಗಳ ಸುತ್ತಿನ ತೇವಾಂಶ, ನಿಂತ ನೀರು ಮತ್ತು ಬಾಡಿದ ಸಸಿಗಳನ್ನು ಗಮನಿಸಿ.",
    patches: "ಹಳದಿಯಾದ ಭಾಗದ ಸಸಿಗಳನ್ನು ಅದರ ಪಕ್ಕದ ಹಸಿರು ಸಸಿಗಳೊಂದಿಗೆ ಹೋಲಿಸಿ. ತಗ್ಗು ಪ್ರದೇಶದಲ್ಲಿ ನೀರು ನಿಂತಿದೆಯೇ ಹಾಗೂ ಎಲೆಗಳ ಮೇಲೆ ಕಲೆಗಳು ಅಥವಾ ಕೀಟಗಳಿವೆಯೇ ಎಂದು ನೋಡಿ.",
    older: "ಹಳೆಯ ಎಲೆಗಳು ಮೊದಲು ಹಳದಿಯಾಗಿದ್ದರೆ, ಬಾಧಿತ ಮತ್ತು ಆರೋಗ್ಯಕರ ಸಸಿಗಳನ್ನು ಹೋಲಿಸಿ. ಎಲೆ ಪೂರ್ತಿ ಹಳದಿಯಾಗಿದೆಯೇ ಅಥವಾ ತುದಿಯಿಂದ ಆರಂಭವಾಗಿದೆಯೇ ಎಂದು ನೋಡಿ. ಇತ್ತೀಚಿನ ನೀರಾವರಿ ಅಥವಾ ಗೊಬ್ಬರದ ಬದಲಾವಣೆಗಳನ್ನು ಗಮನಿಸಿ.",
    symptoms: "ಬಾಧಿತ ಸಸಿಯನ್ನು ಪಕ್ಕದ ಆರೋಗ್ಯಕರ ಸಸಿಯೊಂದಿಗೆ ಹೋಲಿಸಿ. ಯಾವ ಎಲೆಗಳು ಮೊದಲು ಬದಲಾದವು, ಕಲೆಗಳು, ಕೀಟ ಹಾನಿ ಅಥವಾ ನಿಂತ ನೀರು ಇದೆಯೇ ಎಂದು ನೋಡಿ. ಕಾರಣ ತಿಳಿಯುವ ಮೊದಲು ಚಿಕಿತ್ಸೆ ಆಯ್ಕೆ ಮಾಡಬೇಡಿ.",
    rice: "ಭತ್ತದ ಬೆಳವಣಿಗೆಯ ಹಂತ ಮತ್ತು ನೀರಾವರಿಯನ್ನು ನಿಯಂತ್ರಿಸಲು ಸಾಧ್ಯವೇ ಎಂದು ನೋಡಿ. ಹೂಬಿಡುವಾಗ ನೀರಿನ ಕೊರತೆಯಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ. ನೀರಾವರಿ ನಿಯಂತ್ರಣ ಇರುವ ಸ್ಥಾಪಿತ ಭತ್ತದ ಗದ್ದೆಯಲ್ಲಿ ನೀರು ತುಂಬಿಸುವ ಮತ್ತು ಕಡಿಮೆ ಮಾಡುವ ಹಂತಗಳನ್ನು ಪರಿಗಣಿಸಬಹುದು.",
    soil: "ಗೊಬ್ಬರದ ಪ್ರಮಾಣ ನಿಗದಿಪಡಿಸುವ ಮೊದಲು ಇತ್ತೀಚಿನ ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಅಥವಾ ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಚೀಟಿ ನೋಡಿ. ಸಾಧ್ಯವಾದರೆ ಬಾಧಿತ ಮತ್ತು ಆರೋಗ್ಯಕರ ಭಾಗಗಳ ಮಣ್ಣನ್ನು ಹೋಲಿಸಿ, ನಿಮ್ಮ ಬೆಳೆಗೆ ಇರುವ ಶಿಫಾರಸು ಬಳಸಿ.",
    weather: "ಬಿತ್ತನೆ ಅಥವಾ ಕೊಯ್ಲಿನ ಸಮಯ ನಿಗದಿಪಡಿಸುವ ಮೊದಲು ಜಿಲ್ಲೆಯ ಇತ್ತೀಚಿನ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ನೋಡಿ. ಜಿಲ್ಲೆ ಮತ್ತು ಬೆಳೆಯ ಹಂತ ತಿಳಿಸಿದರೆ ಅದರಲ್ಲಿ ಏನು ಗಮನಿಸಬೇಕು ಎಂದು ತಿಳಿಸಬಹುದು.",
    scheme: "ನೋಂದಣಿ, ಪಾವತಿ ಸ್ಥಿತಿ ಮತ್ತು ಇ-ಕೆವೈಸಿಗಾಗಿ ಅಧಿಕೃತ ಪಿಎಂ ಕಿಸಾನ್ ತಾಣ ಬಳಸಿ. ಅರ್ಹತೆಗಾಗಿ ಸ್ಥಳೀಯ ಕೃಷಿ ಕಚೇರಿ ಸಂಪರ್ಕಿಸಿ. ಆಧಾರ್, ಒಟಿಪಿ ಅಥವಾ ಬ್ಯಾಂಕ್ ವಿವರಗಳನ್ನು ಇಲ್ಲಿ ಹಂಚಬೇಡಿ.",
    clarify: "ಬೆಳೆ, ಅದರ ಬೆಳವಣಿಗೆಯ ಹಂತ ಮತ್ತು ಕಂಡ ಬದಲಾವಣೆ ತಿಳಿಸಿ. ಸಸಿಯ ಸಮಸ್ಯೆಯಾದರೆ ಯಾವ ಭಾಗ ಬಾಧಿತವಾಗಿದೆ ಮತ್ತು ಅದು ಯಾವಾಗ ಆರಂಭವಾಯಿತು ಎಂದು ತಿಳಿಸಿ.",
  },
} satisfies Record<Language, Record<string, string>>;

const patch = /\b(patchy|patches|patch)\b|जगह.जगह|टुकड़ों|ಕೆಲವೆಡೆ|ತೇಪೆ/i;
const age = /\b(older|lower|newer|younger)\b|पुरानी|नई पत्त|ಹಳೆಯ|ಹೊಸ ಎಲೆ/i;
const symptom = /\b(yellow\w*|pest\w*|disease\w*|leaf|leaves|wilt\w*|spots?)\b|पीली|पीले|पत्ती|कीट|रोग|ಹಳದಿ|ಎಲೆ|ಕೀಟ|ರೋಗ/i;
const lowAreas = /\b(low spots?|low areas?|low.lying|puddles?)\b|निचली|तಗ್ಗು|ತಗ್ಗು/i;

export function localAdvice(input: AdvisoryInput, evidence: Passage[], quality?: PhotoQuality) {
  const t = replies[input.language];
  const ids = new Set(evidence.map(({ id }) => id));
  const latest = input.question;
  const earlier = input.history?.map(({ question }) => question).join("\n") ?? input.previousQuestion ?? "";
  const context = latest + "\n" + earlier;
  const attachment = input.predictionInput?.kind;
  if (attachment === "soil") return t.forecast;
  const photo = attachment === "leaf" ? t.photo : "";
  const photoTip = quality && quality !== "no_obvious_issue" ? t[quality] : "";

  if (symptom.test(latest) || (ids.has("extension") && (patch.test(latest) || age.test(latest) || lowAreas.test(latest)))) {
    const hasPatches = patch.test(context);
    const knownOlder = /\b(older|lower)\b|पुरानी|ಹಳೆಯ/i.test(context);
    const advice = lowAreas.test(latest) ? t.low : hasPatches ? t.patches : knownOlder ? t.older : t.symptoms;
    return [photoTip, photo, advice].filter(Boolean).join("\n\n");
  }
  if (photo) return [photoTip, photo, t.symptoms].filter(Boolean).join("\n\n");
  if (ids.has("pm-kisan") && /kisan|किसान|ಕಿಸಾನ್|e-?kyc|payment|किस्त|ಕಂತು/i.test(latest)) return t.scheme;
  if (ids.has("rice-water") && /water|irrigat|सिंचाई|पानी|ನೀರು|ನೀರಾವರಿ/i.test(context)) return t.rice;
  if (ids.has("soil-test")) return t.soil;
  if (ids.has("weather")) return t.weather;
  return t.clarify;
}
