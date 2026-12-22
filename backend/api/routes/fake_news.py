from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.src.inference.fake_news_predictor import (
    predict_fake_news
)

router = APIRouter(
    prefix="/api/v1/fake-news",
    tags=["Fake News Detection"]
)


class FakeNewsRequest(BaseModel):

    headline: str = Field(
        default="",
        max_length=1000
    )

    article: str = Field(
        default="",
        max_length=50000
    )

    language: str = Field(
        default="auto",
        pattern="^(auto|en|hi)$"
    )


@router.post("/predict")
def detect_fake_news(request: FakeNewsRequest):

    try:

        result = predict_fake_news(
            request.headline,
            request.article,
            request.language
        )

        return {
            "success": True,
            "data": result
        }

    except (ValueError, TypeError) as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )