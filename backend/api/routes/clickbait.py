from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.src.inference.clickbait_predictor import (
    predict_clickbait
)

router = APIRouter(
    prefix="/api/v1/clickbait",
    tags=["Clickbait Detection"]
)


class ClickbaitRequest(BaseModel):
    headline: str = Field(
        ...,
        min_length=1,
        max_length=1000
    )


@router.post("/predict")
def detect_clickbait(request: ClickbaitRequest):

    try:
        result = predict_clickbait(request.headline)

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