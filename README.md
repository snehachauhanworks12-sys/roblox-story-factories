# Roblox AI YouTube Factory

Generate an original Roblox-inspired story, AI narration, and a simple scene-card video. The project can upload that MP4 to YouTube through the YouTube Data API. It does not capture gameplay or create 3D game footage: the video is assembled from locally rendered title/scene cards and generated narration.

The GitHub Actions workflow runs only when manually dispatched. Every run creates downloadable artifacts. A YouTube upload happens only when the run's `confirm_publish` input is explicitly set to `YES`; uploads default to **private** visibility.

## What it creates

```text
artifacts/
├── story.json
├── narration.mp3
├── video.mp4
├── scene-01.jpg
└── ...
```

Stories are generated as original, family-friendly gaming fiction. Review the story, video, audience designation, and YouTube metadata before making a video public.

## Run locally

Requirements: Python 3.11+, FFmpeg/ffprobe on `PATH`, and an OpenAI API key.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install .
cp .env.example .env
```

Set `OPENAI_API_KEY` in your shell (or load your local `.env` with a tool of your choice), then generate:

```bash
export OPENAI_API_KEY="your-key"
python -m roblox_story_factory.cli \
  --topic "A player discovers a hidden level in an obstacle course" \
  --output-dir artifacts
```

The local `.env` file, credentials, and generated artifacts are ignored by Git. Never paste credentials into source files, commits, issues, or logs.

## Configure GitHub Actions

Add these under **Settings → Secrets and variables → Actions**:

| Name | Type | Needed for |
| --- | --- | --- |
| `OPENAI_API_KEY` | Secret | Every generation run |
| `YOUTUBE_CLIENT_ID` | Secret | Upload runs |
| `YOUTUBE_CLIENT_SECRET` | Secret | Upload runs |
| `YOUTUBE_REFRESH_TOKEN` | Secret | Upload runs |

Optional Actions variables:

| Name | Default | Description |
| --- | --- | --- |
| `OPENAI_MODEL` | `gpt-4o-mini` | Story generation model |
| `OPENAI_TTS_MODEL` | `tts-1` | OpenAI text-to-speech model |
| `OPENAI_TTS_VOICE` | `alloy` | OpenAI text-to-speech voice |
| `YOUTUBE_PRIVACY_STATUS` | `private` | `private`, `unlisted`, or `public` |
| `YOUTUBE_MADE_FOR_KIDS` | unset | Required for upload; set explicitly to `true` or `false` based on the content |

To run it, open **Actions → Roblox Story Factory → Run workflow**, enter a story topic, and keep `confirm_publish` at `NO` to generate artifacts only. Set it to `YES` to upload the video; YouTube OAuth secrets and the made-for-kids variable must then be configured. Public visibility must be selected explicitly with the `YOUTUBE_PRIVACY_STATUS` variable.

### Set up YouTube OAuth

1. In Google Cloud, create a project, enable the YouTube Data API v3, and configure OAuth consent for the account that owns the channel.
2. Create an OAuth client ID of type **Desktop app** and download its client JSON outside the repository.
3. Install the project dependencies locally, then run:

   ```bash
   python scripts/get_youtube_refresh_token.py --client-secrets /path/to/client_secret.json
   ```

4. Sign in with the channel account. Save the printed client ID, client secret, and refresh token as the three `YOUTUBE_*` GitHub Actions secrets above. Treat the printed refresh token as a password; do not commit or publish it.

The workflow keeps YouTube credentials out of the generation step. Its separate upload step runs only after `confirm_publish=YES`. GitHub Actions logs should never print secret values.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
