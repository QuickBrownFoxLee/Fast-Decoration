from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas import GenerationRequest, GenerationResponse, HealthResponse
from app.core.config import get_settings
from app.services.image_service import ImageGenerationError, QwenImageService, get_image_service


router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        model=settings.qwen_image_model,
        dashscope_base_url=settings.dashscope_base_url,
        api_key_configured=bool(settings.dashscope_api_key.strip()),
        output_dir=str(settings.output_dir),
    )


@router.post("/generate", response_model=GenerationResponse)
def generate(
    payload: GenerationRequest,
    image_service: QwenImageService = Depends(get_image_service),
) -> GenerationResponse:
    try:
        return image_service.generate(payload)
    except ImageGenerationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
