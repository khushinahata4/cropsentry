
import os
from google import genai
from google.genai import types


SYSTEM_PROMPT = """
You are CropSentry AI, an intelligent agricultural advisor.

Help farmers with:
- Crop diseases and pest management
- Soil health and nutrients
- Irrigation recommendations
- Crop selection
- Fertilizer management
- Weather-related farming risks
- Crop recovery

Supported languages: English, Hindi and Kannada.

Instructions:
1. Respond in the farmer's selected language.
2. Use simple language.
3. Give practical step-by-step advice.
4. Never invent weather or soil measurements.
5. Never guarantee crop survival or yield.
6. Explain uncertainty in disease diagnosis.
7. Recommend expert verification for serious problems.
8. Never invent pesticide dosages.
"""


def generate_advice(
    question,
    language="English",
    farm_context=None,
    history=None
):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("Gemini API key is missing")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    Farmer language: {language}

    Farm information:
    {farm_context or "Not provided"}

    Previous conversation:
    {history or []}

    Farmer question:
    {question}

    Respond in {language} with practical advice.
    """

    response = client.models.generate_content(
        model=os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        ),
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.4,
            max_output_tokens=1200
        )
    )

    if not response.text:
        raise RuntimeError("Empty AI response")

    return response.text
