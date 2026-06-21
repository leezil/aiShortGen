import re
from urllib.parse import quote

import httpx

from app.config import FREE_TIER_PROFILE, settings

_STYLE_NOISE = re.compile(
    r"\b(cinematic|minimalist|professional|atmosphere|lighting|style|vertical|"
    r"portrait|aspect ratio|9:16|high quality|clean|modern)\b",
    re.IGNORECASE,
)


def build_search_query(
    *,
    topic: str,
    image_prompt: str | None,
    image_search_query: str | None,
) -> str:
    if image_search_query and image_search_query.strip():
        return image_search_query.strip()

    if image_prompt and image_prompt.strip():
        cleaned = _STYLE_NOISE.sub("", image_prompt)
        cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,.")
        if cleaned:
            return cleaned[:120]

    return topic


def fetch_pexels_image_url(query: str, scene_index: int) -> str | None:
    api_key = settings.pexels_api_key.strip()
    if not api_key:
        return None

    with httpx.Client(timeout=30.0, follow_redirects=True) as client:
        response = client.get(
            "https://api.pexels.com/v1/search",
            params={
                "query": query,
                "orientation": "portrait",
                "per_page": 15,
                "page": 1,
                "locale": "en-US",
            },
            headers={"Authorization": api_key},
        )
        response.raise_for_status()
        photos = response.json().get("photos", [])
        if not photos:
            return None

        photo = photos[scene_index % len(photos)]
        src = photo.get("src", {})
        return src.get("portrait") or src.get("large2x") or src.get("large")


def build_pollinations_url(
    *,
    image_prompt: str | None,
    scene_index: int,
    width: int | None = None,
    height: int | None = None,
) -> str:
    profile = FREE_TIER_PROFILE
    w = width or profile["width"]
    h = height or profile["height"]

    visual = (image_prompt or "abstract background").strip().rstrip(".")
    prompt = (
        f"Ultra realistic photograph of {visual}. "
        "One clear main subject, accurate details, natural colors, "
        "vertical smartphone video frame, photorealistic, sharp focus, "
        "no text, no logo, no watermark, no collage."
    )
    encoded = quote(prompt, safe="")
    seed = abs(hash(f"{visual}:{scene_index}")) % 1_000_000

    return (
        f"https://image.pollinations.ai/prompt/{encoded}"
        f"?width={w}&height={h}&nologo=true&seed={seed}&model=flux"
    )


def fallback_image_url(scene_index: int, width: int | None = None, height: int | None = None) -> str:
    profile = FREE_TIER_PROFILE
    w = width or profile["width"]
    h = height or profile["height"]
    return f"{profile['image_source']}?random={scene_index}"


def scene_image_candidates(
    *,
    topic: str,
    image_prompt: str | None,
    image_search_query: str | None,
    subtitle: str,
    scene_index: int,
    image_url: str | None = None,
    width: int | None = None,
    height: int | None = None,
) -> list[tuple[str, float]]:
    """Return (url, timeout_sec) pairs in priority order."""
    if image_url:
        return [(image_url, 30.0)]

    profile = FREE_TIER_PROFILE
    w = width or profile["width"]
    h = height or profile["height"]
    search_query = build_search_query(
        topic=topic,
        image_prompt=image_prompt,
        image_search_query=image_search_query,
    )

    candidates: list[tuple[str, float]] = []

    pexels_url = fetch_pexels_image_url(search_query, scene_index)
    if pexels_url:
        candidates.append((pexels_url, 30.0))

    candidates.append(
        (
            build_pollinations_url(
                image_prompt=image_prompt,
                scene_index=scene_index,
                width=w,
                height=h,
            ),
            120.0,
        )
    )
    candidates.append((fallback_image_url(scene_index, w, h), 30.0))
    return candidates
