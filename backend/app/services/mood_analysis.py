
import json

import httpx

from app.schemas.mood import (
    MoodAnalysisRequest,
    MoodAnalysisResponse,
)


OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """
You are Resonance, an AI music discovery assistant.

Analyse the user's description and return a structured
emotional and musical profile.

FIELD DEFINITIONS:

summary:
A short, natural-language summary. Never include field
names, JSON fragments or lists of instructions.

emotional_state:
The actual emotions or physical states the user describes.
Examples: exhaustion, sadness, nostalgia, excitement.
Do not put musical preferences here.

energy_level:
How energetic the user feels.
Allowed values: low, moderate, high.

emotional_valence:
The positivity or negativity of the user's feelings.
Allowed values: negative, neutral, positive.
Low energy does not automatically mean negative valence.

desired_experience:
What the user wants from listening to music.
Examples: relaxation, comfort, emotional release,
motivation, atmosphere.

musical_characteristics:
Musical qualities suitable for the request.
Consider tempo, instrumentation, dynamics, atmosphere,
intensity, texture and production.

context:
Relevant circumstances explicitly communicated by the user.

RULES:

- Never diagnose mental health conditions.
- Never invent songs or artists.
- Never assume a genre represents a particular mood.
- Do not confuse emotions with desired experiences.
- Do not invent feelings that the user hasn't expressed.
- Keep all fields relevant and concise.
- Return only valid JSON matching the provided schema.
"""

async def analyse_mood(
    request: MoodAnalysisRequest,
) -> MoodAnalysisResponse:

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "format": MoodAnalysisResponse.model_json_schema(),
        "options": {
            "temperature": 0.2,
        },
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": request.description,
            },
        ],
    }

    async with httpx.AsyncClient(timeout=600.0) as client:
        response = await client.post(
            OLLAMA_URL,
            json=payload,
        )

        response.raise_for_status()

    result = response.json()

    content = result["message"]["content"]

    analysis_data = json.loads(content)

    return MoodAnalysisResponse.model_validate(analysis_data)
