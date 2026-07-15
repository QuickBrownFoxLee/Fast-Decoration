from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, model_validator


MAX_IMAGE_PIXELS = 2048 * 2048
MIN_IMAGE_PIXELS = 512 * 512


class GenerationRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=800, description="用户输入的主提示词")
    negative_prompt: str | None = Field(
        default=None,
        max_length=500,
        description="负向提示词",
    )
    width: int = Field(default=1024, ge=256, le=4096)
    height: int = Field(default=512, ge=256, le=4096)
    model: str | None = Field(default=None, description="Qwen Image 模型名")
    seed: int | None = Field(default=None, ge=0, le=2147483647)
    prompt_extend: bool | None = Field(default=None, description="是否启用提示词扩写")
    watermark: bool | None = Field(default=None, description="是否添加 Qwen-Image 水印")
    save_output: bool = True

    @model_validator(mode="after")
    def validate_image_size(self) -> "GenerationRequest":
        total_pixels = self.width * self.height
        if total_pixels < MIN_IMAGE_PIXELS or total_pixels > MAX_IMAGE_PIXELS:
            raise ValueError("图片总像素需介于 512x512 和 2048x2048 之间。")
        return self


class GenerationResponse(BaseModel):
    image_base64: str
    image_url: str | None = None
    mime_type: str = "image/png"
    saved_path: str | None = None
    seed: int | None = None
    width: int
    height: int
    metadata: dict[str, Any] = Field(default_factory=dict)


class HealthResponse(BaseModel):
    status: str
    model: str
    dashscope_base_url: str
    api_key_configured: bool
    output_dir: str
