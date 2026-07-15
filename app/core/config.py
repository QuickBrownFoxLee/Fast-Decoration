from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Qwen Panorama Service"
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    static_dir: Path = Field(default=BASE_DIR / "static")
    output_dir: Path = Field(default=BASE_DIR / "storage" / "outputs")

    qwen_image_model: str = "qwen-image-2.0"
    dashscope_api_key: str = ""
    dashscope_base_url: str = "https://dashscope.aliyuncs.com"
    dashscope_timeout_seconds: float = 180.0
    dashscope_prompt_extend: bool = True
    dashscope_watermark: bool = False
    dashscope_image_count: int = 1

    default_negative_prompt: str = (
        "blurry, low quality, low resolution, watermark, logo, distorted room "
        "structure, duplicate furniture, fisheye seam, broken perspective"
    )
    prompt_suffix: str = (
        "室内设计摄影，360度全景，equirectangular panorama，"
        "seamless wrap-around walls，high detail，natural lighting"
    )

    @field_validator("static_dir", "output_dir", mode="before")
    @classmethod
    def resolve_project_paths(cls, value: str | Path) -> Path:
        path = Path(value)
        if not path.is_absolute():
            path = BASE_DIR / path
        return path.resolve()

    @field_validator("dashscope_base_url")
    @classmethod
    def normalize_dashscope_base_url(cls, value: str) -> str:
        return value.rstrip("/")


@lru_cache
def get_settings() -> Settings:
    return Settings()
