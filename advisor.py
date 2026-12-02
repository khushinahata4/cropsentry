
import streamlit as st
from google import genai
from google.genai import types

SYSTEM_PROMPT = """
You are CropSentry AI, an agricultural advisor.

You help farmers with:
- Crop selection
- Crop diseases
- Soil health
- Irrigation
- Fertilizer management
- Weather-related crop risks
- Crop recovery recommendations

You support English, Hindi and Kannada.

Instructions:
1. Always answer in the farmer's selected language.
2. Use simple language.
3. Give practical, step-by-step advice.
4. Never invent soil or weather measurements.
5. Explain uncertainty in crop diagnosis.
6. Never guarantee crop survival or yield.
7. Recommend expert verification for serious crop problems.
"""

@st.cache_resource
def get_client():
    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )


def generate_advice(
    question,
    language="English",
    farm_context=None,
    history=None
):

    client = get_client()

    prompt = f"""
    Farmer language: {language}

    Farm information:
    {farm_context or "No farm data provided"}

    Previous conversation:
    {history or []}

    Farmer question:
    {question}

    Respond in {language}.
    Give clear and practical agricultural advice.
    """

    response = client.models.generate_content(
        model=st.secrets.get(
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

    return response.text or "Please try asking again."
