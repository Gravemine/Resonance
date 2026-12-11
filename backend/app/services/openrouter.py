
import json
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

from app.schemas.recommendation import RecommendationResponse
from app.services.combined_analysis import SYSTEM_PROMPT


ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


async def analyse_and_create_direction(
    description: str,
    taste: dict,
) -> RecommendationResponse:

    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL")

    if not api_key or not model:
        raise RuntimeError("OpenRouter configuration is missing.")

    schema = RecommendationResponse.model_json_schema()

    system_prompt = (
        SYSTEM_PROMPT
        + "\n\nReturn ONLY valid JSON. Do not include markdown "
        "or explanations outside the JSON object."
        + "\nFollow this exact JSON schema:\n"
        + json.dumps(schema)
    )

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": json.dumps({
                    "current_request": description,
                    "musical_taste": taste,
                }),
            },
        ],
        "temperature": 0.2,
        "max_tokens": 3000,
        "stream": False,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-Title": "Resonance",
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
        )

        response.raise_for_status()

    result = response.json()
    content = result["choices"][0]["message"].get("content")

    if not content:
        raise ValueError("The AI returned an empty response.")

    parsed_response = json.loads(content)

    return RecommendationResponse.model_validate(parsed_response)
