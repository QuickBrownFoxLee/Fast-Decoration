from __future__ import annotations

import base64
import json
import logging
from datetime import datetime
from threading import Lock
from urllib import error, request
from uuid import uuid4

from app.api.schemas import GenerationRequest, GenerationResponse
from app.core.config import Settings, get_settings


logger = logging.getLogger(__name__)


class ImageGenerationError(RuntimeError):
    """Raised when the remote Qwen Image API cannot complete a request."""


class QwenImageService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._lock = Lock()

    def _build_prompt(self, prompt: str) -> str:
        prompt = prompt.strip()
        suffix = self.settings.prompt_suffix.strip()
        if not suffix:
            return prompt
        if suffix.lower() in prompt.lower():
            return prompt
        return f"{prompt}，{suffix}"

    def _build_negative_prompt(self, payload: GenerationRequest) -> str | None:
        negative_prompt = (payload.negative_prompt or "").strip()
        if negative_prompt:
            return negative_prompt

        fallback = self.settings.default_negative_prompt.strip()
        return fallback or None

    def _build_request_body(self, payload: GenerationRequest, seed: int | None) -> dict:
        parameters: dict[str, object] = {
            "size": f"{payload.width}*{payload.height}",
            "n": self.settings.dashscope_image_count,
            "prompt_extend": (
                payload.prompt_extend
                if payload.prompt_extend is not None
                else self.settings.dashscope_prompt_extend
            ),
            "watermark": (
                payload.watermark
                if payload.watermark is not None
                else self.settings.dashscope_watermark
            ),
        }

        negative_prompt = self._build_negative_prompt(payload)
        if negative_prompt:
            parameters["negative_prompt"] = negative_prompt

        if seed is not None:
            parameters["seed"] = seed

        return {
            "model": payload.model or self.settings.qwen_image_model,
            "input": {
                "messages": [
                    {
                        "role": "user",
                        "content": [{"text": self._build_prompt(payload.prompt)}],
                    }
                ]
            },
            "parameters": parameters,
        }

    def _call_generation_api(self, payload: dict) -> dict:
        api_key = self.settings.dashscope_api_key.strip()
        if not api_key:
            raise ImageGenerationError("未配置 DASHSCOPE_API_KEY，无法调用 Qwen Image API。")

        endpoint = (
            f"{self.settings.dashscope_base_url}"
            "/api/v1/services/aigc/multimodal-generation/generation"
        )
        body = json.dumps(payload).encode("utf-8")
        http_request = request.Request(
            endpoint,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )

        try:
            with request.urlopen(
                http_request,
                timeout=self.settings.dashscope_timeout_seconds,
            ) as response:
                return json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            response_body = exc.read().decode("utf-8", errors="ignore")
            try:
                payload = json.loads(response_body)
                message = payload.get("message") or response_body or str(exc)
            except json.JSONDecodeError:
                message = response_body or str(exc)
            raise ImageGenerationError(f"Qwen Image API 请求失败: {message}") from exc
        except error.URLError as exc:
            raise ImageGenerationError(f"无法连接 Qwen Image API: {exc.reason}") from exc

    def _extract_image_url(self, response_payload: dict) -> str:
        choices = response_payload.get("output", {}).get("choices", [])
        for choice in choices:
            content = choice.get("message", {}).get("content", [])
            for item in content:
                image_url = item.get("image")
                if isinstance(image_url, str) and image_url.strip():
                    return image_url

        message = response_payload.get("message") or "未获取到生成图片地址。"
        raise ImageGenerationError(message)

    def _download_image(self, image_url: str) -> tuple[bytes, str]:
        download_request = request.Request(
            image_url,
            headers={"User-Agent": "Qwen-UI-Demo/1.0"},
            method="GET",
        )
        try:
            with request.urlopen(
                download_request,
                timeout=self.settings.dashscope_timeout_seconds,
            ) as response:
                return response.read(), response.headers.get_content_type() or "image/png"
        except error.URLError as exc:
            raise ImageGenerationError(f"生成成功，但下载图片失败: {exc.reason}") from exc

    def _save_image(self, image_bytes: bytes) -> str:
        filename = f"{datetime.now():%Y%m%d_%H%M%S}_{uuid4().hex[:8]}.png"
        output_path = self.settings.output_dir / filename
        output_path.write_bytes(image_bytes)
        return output_path.as_posix()

    def generate(self, payload: GenerationRequest) -> GenerationResponse:
        with self._lock:
            seed = payload.seed
            request_body = self._build_request_body(payload, seed)

            logger.info(
                "Generating image via Qwen API model=%s size=%sx%s",
                request_body["model"],
                payload.width,
                payload.height,
            )

            response_payload = self._call_generation_api(request_body)
            image_url = self._extract_image_url(response_payload)
            image_bytes, mime_type = self._download_image(image_url)
            saved_path = self._save_image(image_bytes) if payload.save_output else None

            usage = response_payload.get("usage", {})

            return GenerationResponse(
                image_base64=base64.b64encode(image_bytes).decode("utf-8"),
                image_url=image_url,
                mime_type=mime_type,
                saved_path=saved_path,
                seed=seed,
                width=usage.get("width", payload.width),
                height=usage.get("height", payload.height),
                metadata={
                    "model": request_body["model"],
                    "prompt": request_body["input"]["messages"][0]["content"][0]["text"],
                    "negative_prompt": request_body["parameters"].get("negative_prompt"),
                    "prompt_extend": request_body["parameters"]["prompt_extend"],
                    "watermark": request_body["parameters"]["watermark"],
                    "request_id": response_payload.get("request_id"),
                },
            )


_service: QwenImageService | None = None


def get_image_service() -> QwenImageService:
    global _service
    if _service is None:
        _service = QwenImageService(get_settings())
    return _service
