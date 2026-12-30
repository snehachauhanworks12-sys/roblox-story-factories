"""Upload a generated video to YouTube using OAuth refresh-token credentials."""

import argparse
import json
import os
from pathlib import Path
from typing import Any


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Set the {name} environment variable to publish.")
    return value


def _youtube_credentials() -> tuple[str, str, str]:
    return (
        _required_env("YOUTUBE_CLIENT_ID"),
        _required_env("YOUTUBE_CLIENT_SECRET"),
        _required_env("YOUTUBE_REFRESH_TOKEN"),
    )


def upload_video(video_path: Path, metadata: dict[str, Any]) -> str:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    client_id, client_secret, refresh_token = _youtube_credentials()
    privacy = (os.environ.get("YOUTUBE_PRIVACY_STATUS") or "private").strip().lower()
    if privacy not in {"private", "unlisted", "public"}:
        raise ValueError("YOUTUBE_PRIVACY_STATUS must be private, unlisted, or public.")
    made_for_kids_value = _required_env("YOUTUBE_MADE_FOR_KIDS").lower()
    if made_for_kids_value not in {"true", "false"}:
        raise ValueError("YOUTUBE_MADE_FOR_KIDS must be explicitly set to true or false.")
    if not video_path.is_file():
        raise FileNotFoundError(f"Video file does not exist: {video_path}")

    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    credentials.refresh(Request())
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": metadata["title"][:100],
                "description": metadata["description"][:5000],
                "categoryId": "20",
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": made_for_kids_value == "true",
            },
        },
        media_body=MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True),
    )
    response = None
    while response is None:
        _, response = request.next_chunk()
    video_id = response.get("id")
    if not video_id:
        raise RuntimeError("YouTube upload completed without returning a video ID.")
    return video_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload a generated video to YouTube.")
    parser.add_argument("--video", type=Path, required=True, help="Path to the MP4 video.")
    parser.add_argument(
        "--metadata", type=Path, required=True, help="Path to the generated story.json."
    )
    args = parser.parse_args()
    metadata = json.loads(args.metadata.read_text(encoding="utf-8"))
    video_id = upload_video(args.video, metadata)
    print(f"Uploaded YouTube video: https://www.youtube.com/watch?v={video_id}")


if __name__ == "__main__":
    main()
