import gc
import uuid
from pathlib import Path

import httpx
from gtts import gTTS
from moviepy import (
    AudioFileClip,
    ImageClip,
    concatenate_videoclips,
)
from PIL import Image, ImageDraw, ImageFont

from app.config import FREE_TIER_PROFILE, settings
from app.schemas.scene import Project
from app.services.image_service import scene_image_candidates

_render_lock = False

_KOREAN_FONT_CANDIDATES = (
    Path(r"C:\Windows\Fonts\malgun.ttf"),
    Path(r"C:\Windows\Fonts\malgunsl.ttf"),
    Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"),
    Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
)


def _find_korean_font() -> str | None:
    for path in _KOREAN_FONT_CANDIDATES:
        if path.exists():
            return str(path)
    return None


def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int, draw: ImageDraw.ImageDraw) -> str:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        if not paragraph:
            continue
        current = ""
        for char in paragraph:
            candidate = current + char
            if draw.textlength(candidate, font=font) <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = char
        if current:
            lines.append(current)
    return "\n".join(lines)


def _burn_subtitle_onto_image(
    bg_path: Path,
    text: str,
    frame_width: int,
    frame_height: int,
    dest: Path,
) -> Path:
    font_path = _find_korean_font()
    if not font_path:
        raise RuntimeError("Korean font not found for subtitles")

    font_size = max(38, min(54, int(frame_width * 0.058)))
    font = ImageFont.truetype(font_path, font_size)

    img = Image.open(bg_path).convert("RGBA").resize((frame_width, frame_height))
    draw = ImageDraw.Draw(img)

    margin = 28
    max_text_width = frame_width - margin * 2
    wrapped = _wrap_text(text, font, max_text_width, draw)
    bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=10)
    text_h = bbox[3] - bbox[1]

    bar_h = max(150, int(text_h + 56))
    bar_top = frame_height - bar_h
    draw.rectangle([0, bar_top, frame_width, frame_height], fill=(0, 0, 0, 245))

    center_x = frame_width // 2
    center_y = bar_top + bar_h // 2
    for ox in range(-3, 4):
        for oy in range(-3, 4):
            if ox == 0 and oy == 0:
                continue
            draw.multiline_text(
                (center_x + ox, center_y + oy),
                wrapped,
                font=font,
                fill=(0, 0, 0, 255),
                anchor="mm",
                align="center",
                spacing=10,
            )
    draw.multiline_text(
        (center_x, center_y),
        wrapped,
        font=font,
        fill=(255, 255, 255, 255),
        anchor="mm",
        align="center",
        spacing=10,
    )

    img.convert("RGB").save(dest, quality=95)
    return dest


def _download_image(url: str, dest: Path, timeout: float = 120.0) -> Path:
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        dest.write_bytes(response.content)
    return dest


def _fetch_scene_image(scene, topic: str, work_dir: Path, index: int) -> Path:
    img_path = work_dir / f"scene_{index}_img.jpg"
    candidates = scene_image_candidates(
        topic=topic,
        image_prompt=scene.image_prompt,
        image_search_query=getattr(scene, "image_search_query", None),
        subtitle=scene.subtitle,
        scene_index=index,
        image_url=scene.image_url,
    )

    last_error: Exception | None = None
    for url, timeout in candidates:
        try:
            return _download_image(url, img_path, timeout=timeout)
        except Exception as e:
            last_error = e
            continue

    if last_error:
        raise last_error
    raise RuntimeError("No image source available")


def _make_tts(text: str, dest: Path, lang: str = "ko") -> Path:
    tts = gTTS(text=text, lang=lang)
    tts.save(str(dest))
    return dest


def _build_scene_clip(scene, topic: str, work_dir: Path, index: int):
    profile = FREE_TIER_PROFILE

    spoken_text = (scene.subtitle or scene.tts_text or "").strip()
    if not spoken_text:
        spoken_text = "..."

    audio_path = work_dir / f"scene_{index}_audio.mp3"

    _fetch_scene_image(scene, topic, work_dir, index)
    raw_img_path = work_dir / f"scene_{index}_img.jpg"
    framed_path = work_dir / f"scene_{index}_framed.jpg"
    _burn_subtitle_onto_image(
        raw_img_path,
        spoken_text,
        profile["width"],
        profile["height"],
        framed_path,
    )
    _make_tts(spoken_text, audio_path, profile["lang"])

    audio = AudioFileClip(str(audio_path))
    # 씬 길이 = 음성 길이 + 짧은 여백 (고정 6초로 자르지 않음)
    duration = audio.duration + profile.get("scene_gap_sec", 0.3)

    img_clip = (
        ImageClip(str(framed_path))
        .with_duration(duration)
        .resized((profile["width"], profile["height"]))
    )

    video = img_clip.with_audio(audio)
    return video


def render_project(project: Project) -> str:
    global _render_lock
    if _render_lock:
        raise RuntimeError("Another render is in progress")

    _render_lock = True
    work_dir = settings.outputs_dir / f"work_{project.id}"
    work_dir.mkdir(parents=True, exist_ok=True)
    clips = []

    try:
        profile = FREE_TIER_PROFILE
        for i, scene in enumerate(project.script.scenes[: profile["max_scenes"]]):
            clip = _build_scene_clip(scene, project.topic, work_dir, i)
            clips.append(clip)

        if not clips:
            raise ValueError("No scenes to render")

        final = concatenate_videoclips(clips, method="compose")
        output_name = f"{project.id}_{uuid.uuid4().hex[:8]}.mp4"
        output_path = settings.outputs_dir / output_name

        final.write_videofile(
            str(output_path),
            fps=profile["fps"],
            codec=profile["video_codec"],
            audio_codec=profile["audio_codec"],
            preset=profile["preset"],
            threads=profile["threads"],
            logger=None,
        )

        final.close()
        for clip in clips:
            clip.close()
        gc.collect()

        return f"/api/v1/outputs/{output_name}"
    finally:
        _render_lock = False
