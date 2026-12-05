import type { Topic } from "./query.ts";
import type { Source, State } from "./options.ts";

export type Passage = Source & {
  states?: readonly State[];
  keywords: string;
  topic?: Topic;
  crops?: readonly string[];
  text: string;
};

// Editorial summaries and official resource pointers. Local agronomic
// recommendations require a reviewed state or district advisory.
export const passages: Passage[] = [
  {
    id: "rice-water",
    topic: "water", crops: ["rice"],
    title: "Rice water management",
    publisher: "IRRI Rice Knowledge Bank",
    url: "https://www.knowledgebank.irri.org/step-by-step-production/growth/water-management",
    scope: "General rice guidance",
    keywords: "rice paddy dhan dhaan dhany bhatta bhat battakke bhattakke nel sinchai neeru neeravari irrigation water watering flood alternate wet dry awd धान चावल सिंचाई पानी भात ಭತ್ತ ಅಕ್ಕಿ ನೀರು ನೀರಾವರಿ",
    text: "In irrigated lowland rice with control over irrigation, alternate wetting and drying uses wet and dry cycles after establishment. Water management depends on the production system and crop stage. Avoid water stress around flowering. Ask how the rice was established, its growth stage, and whether irrigation can be controlled before discussing options.",
  },
  {
    id: "soil-test",
    topic: "soil",
    title: "Soil Health Card",
    publisher: "Government of India",
    url: "https://soilhealth.dac.gov.in/",
    scope: "India",
    keywords: "soil mitti mann mannina test testing ph nutrient fertilizer fertiliser npk compost manure nitrogen khad urvarak khaad मृदा मिट्टी जाँच खाद उर्वरक पोषक ಗೊಬ್ಬರ ಮಣ್ಣು ಮಣ್ಣಿನ ಪರೀಕ್ಷೆ ಪೋಷಕಾಂಶ",
    text: "Soil Health Cards report measured soil indicators and provide fertiliser recommendations. Use a recent sample from the field and its crop-specific recommendation before choosing nutrient rates. Different fields can require different treatment. Ask for the crop and the soil test results if a rate is requested.",
  },
  {
    id: "weather",
    topic: "weather",
    title: "Agrometeorological advisories",
    publisher: "India Meteorological Department",
    url: "https://agromet.imd.gov.in/",
    scope: "India · find local advisories",
    keywords: "rain rainfall weather forecast wind heat frost storm barish baarish mausam male maleya cotton soybean wheat sow sowing planting harvest spray मौसम वर्षा बारिश बुवाई कटाई ಗಾಳಿ ಹವಾಮಾನ ಮಳೆ ಬಿತ್ತನೆ ಕೊಯ್ಲು",
    text: "Use the current IMD agrometeorological bulletin for the district for weather-sensitive decisions such as sowing, harvest, irrigation, and spraying. This reference is a bulletin directory and contains no live forecast in the excerpts. Ask for the district, crop, and timing when these determine the answer.",
  },
  {
    id: "pm-kisan",
    topic: "scheme",
    title: "PM-KISAN official portal",
    publisher: "Government of India",
    url: "https://pmkisan.gov.in/",
    scope: "India",
    keywords: "pm kisan pmkisan farmer scheme yojana registration ekyc payment installment subsidy benefit samman nidhi e-kyc योजना किसान किस्त पंजीकरण किसानसम्मान ಕಿಸಾನ್ ಯೋಜನೆ ಕಂತು ನೋಂದಣಿ",
    text: "PM-KISAN is a central farmer income-support scheme with eligibility and exclusion rules. The official portal provides registration, status and e-KYC services. Verify current eligibility with the portal or a local office. Do not ask the user to share Aadhaar numbers, OTPs, or banking information in chat.",
  },
  {
    id: "extension",
    topic: "health",
    title: "Agricultural extension and Krishi Vigyan Kendras",
    publisher: "Indian Council of Agricultural Research",
    url: "https://icar.gov.in/",
    scope: "India · find local extension support",
    keywords: "pest insects disease yellow yellowing brown leaf curl spots wilt fungus patchy patches older lower leaves kida rog keeda patta peela aphid borers pesticide कीट रोग पीले पीला पत्ते पत्तियाँ पत्तियां धब्बे मुरझाना ಕೀಟ ರೋಗ ಎಲೆ ಎಲೆಗಳು ಎಲೆಗಳ ಹಳದಿ ಹಳದಿಯಾಗಿವೆ ಕಲೆ ಬಾಡುವಿಕೆ",
    text: "A single symptom can have multiple causes. Record the crop, growth stage, affected plant parts, distribution of symptoms, recent weather and irrigation, and district. Compare healthy and affected plants. Look for differences in water depth, visible leaf spots or insect damage. A symptom pattern guides inspection and may help a local KVK or agriculture office identify appropriate options from physical samples.",
  },
  {
    id: "rice-yellowing",
    topic: "health", crops: ["rice"],
    title: "Inspecting yellowing in rice",
    publisher: "CropSentry field checklist",
    url: "https://www.knowledgebank.irri.org/",
    scope: "General rice guidance",
    keywords: "rice paddy dhan dhaan bhatta yellow yellowing pale patches patchy older lower leaves chlorosis standing low spots water धान पीले पीली पीलापन पुरानी भತ್ತ ಹಳದಿ ಹಳೆಯ ನೀರು",
    text: "Rice leaves can turn yellow for several reasons. Start by comparing leaves of the same age on affected and healthy plants. Record whether older leaves fade evenly or whether individual leaves have distinct spots. If the farmer reports patchy yellowing, compare water standing in and outside the affected area. Standing water concentrated around affected plants makes drainage worth checking. Similar water levels make other clues, such as spots or insect damage, more useful. Keep a dated photo to track spread. Use field or soil evidence before changing fertilizer or spray.",
  },
  {
    id: "rice-streaks",
    topic: "health", crops: ["rice"],
    title: "Comparing streaks and spots on rice leaves",
    publisher: "CropSentry field checklist",
    url: "https://www.knowledgebank.irri.org/",
    scope: "General rice guidance",
    keywords: "rice paddy dhan dhaan bhatta blight bacterial streak streaks lesion narrow brown reddish line linear flag panicle spots gray veins धान धारियाँ झुलसा ಭತ್ತ ಗೆರೆ ಕಲೆ ರೋಗ",
    text: "For a rice leaf with brown marks, record whether the marks are short lines between veins, separate spots, or long lesions from a tip or margin. A wide photo may not show the distinction. Check upper leaves and whether new areas are affected. If spreading, take photos and affected material to a local extension office before choosing a spray; controls for bacterial and fungal causes differ.",
  },
  {
    id: "rice-flowering-water",
    topic: "water", crops: ["rice"],
    title: "Water decisions near rice flowering",
    publisher: "IRRI Rice Knowledge Bank",
    url: "https://www.knowledgebank.irri.org/step-by-step-production/growth/water-management",
    scope: "General rice guidance",
    keywords: "rice paddy dhan dhaan bhatta flower flowering heading panicle water waterlogging irrigation drainage awd सिंचाई धान पानी फूल ಭತ್ತ ಹೂಬಿಡುವಾಗ ನೀರಾವರಿ ನೀರು",
    text: "Identify whether the crop is at flowering before deciding to change its water schedule. Where irrigation can be controlled, avoid allowing flowering rice to experience water stress. Do not infer a field's water depth from a photo. Check the actual field and whether rainfall or blocked outlets are making parts of it behave differently.",
  },
  {
    id: "tomato-spots",
    topic: "health", crops: ["tomato"],
    title: "Distinguishing look-alike spots on tomato",
    publisher: "CropSentry field checklist",
    url: "https://extension.umn.edu/plant-diseases/tomato-leaf-spot-diseases",
    scope: "General tomato guidance",
    keywords: "tomato tomatoes tamatar spots spot brown rings early blight septoria pale center spotted lower leaves टमाटर धब्बे ಟೊಮೇಟೊ ಟೊಮ್ಯಾಟೊ ಕಲೆಗಳು",
    text: "Check larger dark lesions for distinct concentric rings. Compare with numerous smaller pale-centered spots and look for tiny dark dots inside those spots. These observations can help distinguish early blight and Septoria-like symptoms, but overlapping signs in photos do not confirm either. Photograph the top and underside of an affected leaf, and record whether lower leaves were affected first.",
  },
  {
    id: "pm-kisan-payment",
    topic: "scheme",
    title: "PM-KISAN payment and verification",
    publisher: "Government of India",
    url: "https://pmkisan.gov.in/",
    scope: "India",
    keywords: "pmkisan pm kisan payment status stopped pending installment instalment ekyc bank registration किसान किस्त रुकी भुगतान ಪಿಎಂ ಕಿಸಾನ್ ಕಂತು ಪಾವತಿ",
    text: "Use the official PM-KISAN portal to check beneficiary status and see whether e-KYC and registration details are marked complete. If details are complete but an expected payment is missing, ask the local agriculture office to review the status. The assistant cannot view a farmer's account. Do not request Aadhaar, OTPs, or bank details in the chat.",
  },
  {
    id: "nutrient-rate",
    topic: "soil",
    title: "Choosing a nutrient rate",
    publisher: "Government of India",
    url: "https://soilhealth.dac.gov.in/",
    scope: "India",
    keywords: "dose rate amount much urea nitrogen fertilizer fertiliser npk nutrients crop stage soil test leaves nutrition khad यूरिया मात्रा खाद उर्वरक मिट्टी ಗೊಬ್ಬರ ಯೂರಿಯಾ ಪ್ರಮಾಣ ಮಣ್ಣು",
    text: "Fertilizer quantity depends on crop, field area, crop stage, soil-test results, and fertilizer already applied. Use the crop-specific Soil Health Card or extension recommendation. Do not infer a nutrient rate from leaf color; visually similar symptoms can result from unrelated causes. Check whether the recommendation refers to nutrient weight or product weight.",
  },
];
