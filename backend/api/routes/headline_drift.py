from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.src.inference.headline_drift_predictor import (
    predict_headline_drift
)

router = APIRouter(
    prefix="/api/v1/headline-drift",
    tags=["Headline Drift Detection"]
)


class HeadlineDriftRequest(BaseModel):

    headline: str = Field(
        ...,
        min_length=1,
        max_length=1000
    )

    article: str = Field(
        ...,
        min_length=1,
        max_length=50000
    )


@router.post("/predict")
def detect_headline_drift(request: HeadlineDriftRequest):

    try:

        result = predict_headline_drift(
            request.headline,
            request.article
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

    except Exception as error:

        raise HTTPException(
            status_code=503,
            detail=f"Headline Drift analysis failed: {str(error)}"
        )