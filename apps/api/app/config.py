from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

API_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = Path(__file__).resolve().parents[3]

load_dotenv(ROOT_DIR / ".env")
load_dotenv(API_DIR / ".env")

FREE_TIER_PROFILE = {
    "width": 720,
    "height": 1280,
    "fps": 24,
    "max_duration_sec": 30,
    "max_scenes": 5,
    "scene_duration_sec": 6,
    "scene_gap_sec": 0.3,
    "video_codec": "libx264",
    "audio_codec": "aac",
    "preset": "ultrafast",
    "threads": 1,
    "image_source": "https://picsum.photos/720/1280",
    "tts_engine": "gtts",
    "lang": "ko",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(
            ROOT_DIR / ".env",
            API_DIR / ".env",
            ".env",
        ),
        extra="ignore",
    )

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.1-flash-lite"
    pexels_api_key: str = ""
    cors_origins: str = "http://localhost:3000"
    data_dir: str = "./data"

    @property
    def projects_dir(self) -> Path:
        return Path(self.data_dir) / "projects"

    @property
    def outputs_dir(self) -> Path:
        return Path(self.data_dir) / "outputs"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
