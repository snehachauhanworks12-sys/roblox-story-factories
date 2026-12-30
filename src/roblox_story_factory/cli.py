"""Command-line entry point for generating a story video."""

import argparse
import json
import os
from pathlib import Path

from .story import generate_story
from .video import render_video


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Set the {name} environment variable before running generation.")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a Roblox-inspired story video.")
    parser.add_argument("--topic", required=True, help="Story idea or theme.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("artifacts"),
        help="Directory for generated story, narration, and video files.",
    )
    args = parser.parse_args()
    topic = args.topic.strip()
    if not topic:
        parser.error("--topic cannot be empty.")

    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    story = generate_story(
        api_key=_required_env("OPENAI_API_KEY"),
        model=os.environ.get("OPENAI_MODEL") or "gpt-4o-mini",
        topic=topic,
    )
    metadata_path = output_dir / "story.json"
    metadata_path.write_text(
        json.dumps(story, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    from openai import OpenAI

    client = OpenAI(api_key=_required_env("OPENAI_API_KEY"))
    audio_path = output_dir / "narration.mp3"
    speech = client.audio.speech.create(
        model=os.environ.get("OPENAI_TTS_MODEL") or "tts-1",
        voice=os.environ.get("OPENAI_TTS_VOICE") or "alloy",
        input=story["narration"],
        response_format="mp3",
    )
    audio_path.write_bytes(speech.content)

    video_path = output_dir / "video.mp4"
    render_video(story, audio_path, video_path, output_dir)
    print(f"Generated story: {metadata_path}")
    print(f"Generated narration: {audio_path}")
    print(f"Generated video: {video_path}")


if __name__ == "__main__":
    main()
