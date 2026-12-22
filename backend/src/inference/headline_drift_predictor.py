from typing import Any

import torch
from sentence_transformers import SentenceTransformer, util
from transformers import pipeline



class HeadlineDriftPredictor:

    EMBEDDING_MODEL = (
        "sentence-transformers/"
        "paraphrase-multilingual-MiniLM-L12-v2"
    )

    NLI_MODEL = "cross-encoder/nli-deberta-v3-base"

    def __init__(self):

        self.device = (
            "cuda" if torch.cuda.is_available()
            else "cpu"
        )

        print("Loading Semantic Similarity Model...")

        self.embedding_model = SentenceTransformer(
            self.EMBEDDING_MODEL,
            device=self.device
        )

        print("Loading NLI Model...")

        self.nli_model = pipeline(
            "text-classification",
            model=self.NLI_MODEL,
            device=0 if self.device == "cuda" else -1
        )

        print("Headline Drift Models Loaded.")

    @staticmethod
    def validate_input(headline, article):

        if not isinstance(headline, str):
            raise TypeError("Headline must be a string.")

        if not isinstance(article, str):
            raise TypeError("Article must be a string.")

        headline = headline.strip()
        article = article.strip()

        if not headline:
            raise ValueError("Headline cannot be empty.")

        if not article:
            raise ValueError("Article cannot be empty.")

        if len(headline) > 1000:
            raise ValueError("Headline is too long.")

        if len(article) > 50000:
            raise ValueError("Article is too long.")

        return headline, article

    def calculate_similarity(self, headline, article):

        embeddings = self.embedding_model.encode(
            [headline, article],
            convert_to_tensor=True,
            normalize_embeddings=True
        )

        similarity = util.cos_sim(
            embeddings[0],
            embeddings[1]
        ).item()

        return round(float(similarity), 4)

    def analyze_nli(self, headline, article):

        result = self.nli_model(
            {
                "text": article[:12000],
                "text_pair": headline
            },
            truncation=True
        )

        # Handle dictionary and list responses
        if isinstance(result, list):
            prediction = result[0]
        else:
            prediction = result

        label = prediction["label"].lower()
        score = float(prediction["score"])

        if "entailment" in label:
            verdict = "Supported"

        elif "contradiction" in label:
            verdict = "Contradicted"

        else:
            verdict = "Unclear"

        return {
            "verdict": verdict,
            "nli_label": label,
            "nli_score": round(score, 4)
        }

    def predict(
        self,
        headline: str,
        article: str
    ) -> dict[str, Any]:

        headline, article = self.validate_input(
            headline,
            article
        )

        similarity = self.calculate_similarity(
            headline,
            article
        )

        nli_result = self.analyze_nli(
            headline,
            article
        )

        return {
            "headline": headline,
            "semantic_similarity": similarity,
            "drift_analysis": nli_result,
            "model": {
                "embedding": self.EMBEDDING_MODEL,
                "nli": self.NLI_MODEL
            },
            "status": "success"
        }


_predictor = None


def get_headline_drift_predictor():

    global _predictor

    if _predictor is None:
        _predictor = HeadlineDriftPredictor()

    return _predictor


def predict_headline_drift(headline, article):

    predictor = get_headline_drift_predictor()

    return predictor.predict(headline, article)