"""
Clickbait Prediction Service

Loads the trained Passive-Aggressive model
and predicts whether a headline belongs to
class 0 or class 1.
"""

from pathlib import Path
from typing import Any

import joblib


# =====================================================
# MODEL CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    PROJECT_ROOT
    / "backend"
    / "models"
    / "clickbait"
    / "best_clickbait_model.joblib"
)


# =====================================================
# CLICKBAIT PREDICTOR
# =====================================================

class ClickbaitPredictor:

    def __init__(self, model_path: Path = MODEL_PATH):

        self.model_path = Path(model_path)

        self.model = None

        self.load_model()

    # -------------------------------------------------
    # LOAD MODEL
    # -------------------------------------------------

    def load_model(self) -> None:

        if not self.model_path.exists():

            raise FileNotFoundError(
                f"Clickbait model not found: {self.model_path}"
            )

        self.model = joblib.load(self.model_path)

        if not hasattr(self.model, "predict"):

            raise TypeError(
                "Loaded artifact does not support prediction."
            )

    # -------------------------------------------------
    # VALIDATE INPUT
    # -------------------------------------------------

    @staticmethod
    def validate_headline(headline: str) -> str:

        if not isinstance(headline, str):

            raise TypeError(
                "Headline must be a string."
            )

        headline = headline.strip()

        if not headline:

            raise ValueError(
                "Headline cannot be empty."
            )

        if len(headline) > 1000:

            raise ValueError(
                "Headline cannot exceed 1000 characters."
            )

        return headline

    # -------------------------------------------------
    # PREDICT
    # -------------------------------------------------

    def predict(self, headline: str) -> dict[str, Any]:

        headline = self.validate_headline(headline)

        prediction = int(
            self.model.predict([headline])[0]
        )

        if not hasattr(self.model, "predict_proba"):
            raise RuntimeError(
                "The loaded model is not calibrated. Retrain it with the updated training script."
            )

        probabilities = self.model.predict_proba([headline])[0]
        classes = list(self.model.classes_)
        predicted_index = classes.index(prediction)
        confidence = float(probabilities[predicted_index])
        clickbait_probability = float(probabilities[classes.index(1)])
        non_clickbait_probability = float(probabilities[classes.index(0)])

        return {
            "headline": headline,
            "prediction": prediction,
            "confidence": round(confidence, 4),
            "confidence_percent": round(confidence * 100, 2),
            "clickbait_probability": round(clickbait_probability, 4),
            "non_clickbait_probability": round(non_clickbait_probability, 4),
            "model": "Calibrated Passive-Aggressive",
            "model_version": "1.1-calibrated",
            "status": "success",
        }


# =====================================================
# SINGLETON INSTANCE
# =====================================================

_predictor = None


def get_clickbait_predictor() -> ClickbaitPredictor:

    global _predictor

    if _predictor is None:

        _predictor = ClickbaitPredictor()

    return _predictor


# =====================================================
# CONVENIENCE FUNCTION
# =====================================================

def predict_clickbait(headline: str) -> dict[str, Any]:

    predictor = get_clickbait_predictor()

    return predictor.predict(headline)