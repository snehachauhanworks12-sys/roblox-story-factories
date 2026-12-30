"""Create a simple narrated slideshow video with locally rendered scene cards."""

import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


WIDTH = 1280
HEIGHT = 720
BACKGROUND = (21, 28, 54)
ACCENT = (91, 207, 250)
TEXT = (247, 249, 255)
MUTED = (192, 202, 222)


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def _draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    left: int,
    top: int,
    max_width: int,
    fill: tuple[int, int, int],
    line_gap: int,
) -> int:
    line_height = draw.textbbox((0, 0), "Ag", font=font)[3]
    for line in _wrap(draw, text, font, max_width):
        draw.text((left, top), line, font=font, fill=fill)
        top += line_height + line_gap
    return top


def _concat_quote(path: Path) -> str:
    value = str(path.resolve()).replace("\\", "\\\\").replace("'", "'\\''")
    return f"'{value}'"


def _render_cards(story: dict[str, Any], output_dir: Path) -> list[Path]:
    cards: list[Path] = []
    for index, scene in enumerate(story["scenes"], start=1):
        image = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((70, 65, WIDTH - 70, HEIGHT - 65), radius=30, fill=(31, 42, 75))
        draw.rounded_rectangle((110, 110, 125, HEIGHT - 110), radius=7, fill=ACCENT)

        draw.text((165, 120), f"SCENE {index:02d}", font=_font(24), fill=ACCENT)
        y = _draw_wrapped(
            draw, scene["heading"], _font(48), 165, 190, 990, TEXT, 14
        )
        _draw_wrapped(
            draw, scene["caption"], _font(30), 165, y + 34, 990, MUTED, 12
        )
        draw.text(
            (165, HEIGHT - 135),
            story["title"][:90],
            font=_font(18),
            fill=(145, 161, 195),
        )
        card_path = output_dir / f"scene-{index:02d}.jpg"
        image.save(card_path, quality=92)
        cards.append(card_path)
    return cards


def _audio_duration(audio_path: Path) -> float:
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(audio_path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("ffprobe is required; install FFmpeg and add it to PATH.") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"Could not inspect narration audio: {exc.stderr.strip()}") from exc
    try:
        duration = float(result.stdout.strip())
    except ValueError as exc:
        raise RuntimeError("ffprobe returned an invalid audio duration.") from exc
    if duration <= 0:
        raise RuntimeError("Narration audio has no duration.")
    return duration


def render_video(
    story: dict[str, Any], audio_path: Path, output_path: Path, output_dir: Path
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    cards = _render_cards(story, output_dir)
    duration_per_card = _audio_duration(audio_path) / len(cards)
    concat_path = output_dir / "scenes.txt"
    concat_lines = [
        f"file {_concat_quote(card)}\nduration {duration_per_card:.6f}"
        for card in cards
    ]
    concat_lines.append(f"file {_concat_quote(cards[-1])}")
    concat_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    command = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_path),
        "-i",
        str(audio_path),
        "-vf",
        "scale=1280:720:force_original_aspect_ratio=decrease,"
        "pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-r",
        "30",
        "-c:v",
        "libx264",
        "-tune",
        "stillimage",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(output_path),
    ]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise RuntimeError("ffmpeg is required; install FFmpeg and add it to PATH.") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"FFmpeg could not render the video: {exc.stderr.strip()}") from exc
