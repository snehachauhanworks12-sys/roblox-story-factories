"""Story generation and response validation."""

import json
from typing import Any


def validate_story(raw: str) -> dict[str, Any]:
    """Parse and validate the model's JSON story response."""
    try:
        story = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("OpenAI returned invalid JSON for the story.") from exc

    if not isinstance(story, dict):
        raise ValueError("The generated story must be a JSON object.")

    for field in ("title", "description", "narration"):
        value = story.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"The generated story is missing a non-empty '{field}'.")
        story[field] = value.strip()

    scenes = story.get("scenes")
    if not isinstance(scenes, list) or not 3 <= len(scenes) <= 8:
        raise ValueError("The generated story must contain between 3 and 8 scenes.")

    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise ValueError(f"Scene {index} must be a JSON object.")
        for field in ("heading", "caption"):
            value = scene.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Scene {index} is missing a non-empty '{field}'.")
            scene[field] = value.strip()

    return story


def generate_story(api_key: str, model: str, topic: str) -> dict[str, Any]:
    """Generate an original short story and scene cards with the OpenAI API."""
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    completion = client.chat.completions.create(
        model=model,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Write original, family-friendly Roblox-inspired gaming stories. "
                    "Use original characters and fictional game worlds, not existing "
                    "characters, scripts, or copyrighted story plots. Return JSON with "
                    "title, description, narration, and scenes. Include 3 to 8 scenes; "
                    "each scene has heading and caption. Keep the narration suitable "
                    "for a short YouTube video and the captions concise."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Create one original story about this topic: {topic.strip()}. "
                    "Return valid JSON only."
                ),
            },
        ],
    )
    content = completion.choices[0].message.content
    if not content:
        raise ValueError("OpenAI returned an empty story response.")
    return validate_story(content)
