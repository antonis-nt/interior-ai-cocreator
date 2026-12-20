import json

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

client = OpenAI()


# Co-creative condition

def get_design_suggestions(user_preferences: str) -> list[dict]:
    """
    Takes the user's general interior-design preferences and returns
    three different design directions.
    """

    prompt = f"""
You are an interior-design co-creation assistant.

The user wants to redesign a room and gave these preferences:

"{user_preferences}"

Suggest exactly 3 clearly different interior-design directions.

The suggestions should help the user explore different creative possibilities.
Do not make them too similar.

For each suggestion provide:
- a short style name
- a short description of the colors, materials, furniture, lighting, and mood

Keep every description concise and easy for a non-designer to understand.

Return ONLY valid JSON in exactly this format:

[
  {{
    "name": "Style name",
    "description": "Short description"
  }},
  {{
    "name": "Style name",
    "description": "Short description"
  }},
  {{
    "name": "Style name",
    "description": "Short description"
  }}
]
"""

    response = client.responses.create(
        model="gpt-6-luna",
        input=prompt,
        reasoning={"effort": "none"},
        max_output_tokens=500,
        store=False,
    )

    raw_text = response.output_text.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.replace("```json", "", 1)
        raw_text = raw_text.replace("```", "")
        raw_text = raw_text.strip()

    suggestions = json.loads(raw_text)

    if not isinstance(suggestions, list) or len(suggestions) != 3:
        raise ValueError(
            "The LLM did not return exactly 3 design suggestions."
        )

    for suggestion in suggestions:

        if "name" not in suggestion or "description" not in suggestion:
            raise ValueError(
                "A design suggestion is missing required information."
            )

    return suggestions


# One-shot condition

def get_one_shot_design(user_preferences: str) -> dict:
    """
    Converts the user's request into one interior-design direction.

    This happens internally. The participant does not choose between
    alternatives or interact with this design-planning step.
    """

    prompt = f"""
You are an interior-design assistant.

The user wants to redesign a room and gave these preferences:

"{user_preferences}"

Create ONE clear interior-design direction that best matches the user's request.

Provide:
- a short style name
- a short description covering colors, materials, furniture, lighting, and mood

Respect anything the user says should remain unchanged.

Keep the description concise and practical.

Return ONLY valid JSON in exactly this format:

{{
  "name": "Style name",
  "description": "Short description"
}}
"""

    response = client.responses.create(
        model="gpt-6-luna",
        input=prompt,
        reasoning={"effort": "none"},
        max_output_tokens=300,
        store=False,
    )

    raw_text = response.output_text.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.replace("```json", "", 1)
        raw_text = raw_text.replace("```", "")
        raw_text = raw_text.strip()

    design = json.loads(raw_text)

    if not isinstance(design, dict):
        raise ValueError(
            "The LLM did not return a valid design direction."
        )

    if "name" not in design or "description" not in design:
        raise ValueError(
            "The one-shot design is missing required information."
        )

    return design