from pathlib import Path
from typing import Any
import re

import joblib


PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATHS = {
    "en": (
        PROJECT_ROOT
        / "backend"
        / "models"
        / "fake_news"
        / "best_fake_news_model.joblib"
    ),
    "hi": (
        PROJECT_ROOT
        / "backend"
        / "models"
        / "fake_news"
        / "hindi"
        / "best_hindi_fake_news_model.joblib"
    )
}


class FakeNewsPredictor:

    def __init__(self):

        self.models = {}

        self.load_models()

    def load_models(self):

        for language, path in MODEL_PATHS.items():

            if not path.exists():
                raise FileNotFoundError(
                    f"{language} model not found: {path}"
                )

            model = joblib.load(path)

            if not hasattr(model, "predict"):
                raise TypeError(
                    f"Invalid model for language: {language}"
                )

            self.models[language] = model

        print("English and Hindi Fake News models loaded.")

    @staticmethod
    def detect_language(text: str) -> str:

        hindi_chars = len(
            re.findall(r"[\u0900-\u097F]", text)
        )

        english_chars = len(
            re.findall(r"[a-zA-Z]", text)
        )

        return "hi" if hindi_chars > english_chars else "en"

    @staticmethod
    def validate_input(headline, article):

        if not isinstance(headline, str):
            raise TypeError("Headline must be a string.")

        if not isinstance(article, str):
            raise TypeError("Article must be a string.")

        headline = headline.strip()
        article = article.strip()

        if not headline and not article:
            raise ValueError(
                "Headline or article is required."
            )

        if len(headline) > 1000:
            raise ValueError("Headline too long.")

        if len(article) > 50000:
            raise ValueError("Article too long.")

        return headline, article

    def predict(
        self,
        headline: str,
        article: str,
        language: str = "auto"
    ) -> dict[str, Any]:

        headline, article = self.validate_input(
            headline,
            article
        )

        text = (
            f"Headline: {headline} "
            f"Article: {article}"
        )

        if language == "auto":
            language = self.detect_language(text)

        if language not in self.models:
            raise ValueError(
                "Language must be auto, en or hi."
            )

        model = self.models[language]

        prediction = int(
            model.predict([text])[0]
        )

        if not hasattr(model, "predict_proba"):
            raise RuntimeError(
                "The loaded model is not calibrated. Retrain it with the updated training script."
            )

        probabilities = model.predict_proba([text])[0]
        classes = list(model.classes_)
        real_index = classes.index(1)
        fake_index = classes.index(0)
        real_probability = float(probabilities[real_index])
        fake_probability = float(probabilities[fake_index])
        confidence = float(probabilities[classes.index(prediction)])

        label = "Real" if prediction == 1 else "Fake"

        return {
            "headline": headline,
            "language": language,
            "prediction": prediction,
            "label": label,
            "confidence": round(confidence, 4),
            "confidence_percent": round(confidence * 100, 2),
            "real_probability": round(real_probability, 4),
            "fake_probability": round(fake_probability, 4),
            "model": "Calibrated Passive-Aggressive",
            "model_version": "1.1-calibrated",
            "status": "success"
        }


_predictor = None


def get_fake_news_predictor():

    global _predictor

    if _predictor is None:
        _predictor = FakeNewsPredictor()

    return _predictor


def predict_fake_news(
    headline: str,
    article: str,
    language: str = "auto"
):

    return get_fake_news_predictor().predict(
        headline,
        article,
        language
    )