import json
import time
from pathlib import Path

import joblib
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, PassiveAggressiveClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = ROOT / "backend/data/processed/model_datasets/fake_news/hinfakenews"
MODEL_DIR = ROOT / "backend/models/fake_news/hindi"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

CONFIG = {
    "ngram_range": (1, 2),
    "max_features": 100000,
    "min_df": 2,
    "max_df": 0.98,
    "sublinear_tf": True
}


def load_data(name):

    df = pd.read_csv(DATA_DIR / f"{name}.csv")

    df["headline"] = df["headline"].fillna("").astype(str)
    df["article"] = df["article"].fillna("").astype(str)

    df["text"] = (
        df["headline"] + " " + df["article"]
    ).str.strip()

    df = df[
        (df["text"] != "") &
        (df["label"].isin([0, 1]))
    ].copy()

    return df


def evaluate(model, X, y):

    predictions = model.predict(X)

    return {
        "accuracy": float(accuracy_score(y, predictions)),
        "precision_macro": float(
            precision_score(y, predictions, average="macro", zero_division=0)
        ),
        "recall_macro": float(
            recall_score(y, predictions, average="macro", zero_division=0)
        ),
        "f1_macro": float(
            f1_score(y, predictions, average="macro", zero_division=0)
        ),
        "confusion_matrix": confusion_matrix(y, predictions).tolist(),
        "classification_report": classification_report(
            y, predictions, output_dict=True, zero_division=0
        )
    }


def main():

    train = load_data("train")
    validation = load_data("validation")
    test = load_data("test")

    X_train, y_train = train["text"], train["label"]
    X_val, y_val = validation["text"], validation["label"]
    X_test, y_test = test["text"], test["label"]

    models = {
        "Logistic Regression": Pipeline([
            ("tfidf", TfidfVectorizer(**CONFIG)),
            ("classifier", LogisticRegression(max_iter=2000))
        ]),

        "Passive-Aggressive": Pipeline([
            ("tfidf", TfidfVectorizer(**CONFIG)),
            ("classifier", PassiveAggressiveClassifier(max_iter=2000))
        ])
    }

    trained = {}
    results = {}

    for name, model in models.items():

        print(f"\nTraining {name}...")
        start = time.time()

        model.fit(X_train, y_train)

        metrics = evaluate(model, X_val, y_val)

        trained[name] = model

        results[name] = {
            "training_time": round(time.time() - start, 2),
            "validation": metrics
        }

        print("Validation F1:", metrics["f1_macro"])

    best_name = max(
        results,
        key=lambda name: results[name]["validation"]["f1_macro"]
    )

    # Calibrate using stratified folds from training data only.
    from sklearn.calibration import CalibratedClassifierCV

    calibrated_model = CalibratedClassifierCV(
        estimator=trained[best_name],
        method="sigmoid",
        cv=5,
        ensemble=True,
    )
    calibrated_model.fit(X_train, y_train)
    trained[best_name] = calibrated_model
    best_model = calibrated_model

    test_metrics = evaluate(best_model, X_test, y_test)

    for name, model in trained.items():

        filename = name.lower().replace(" ", "_").replace("-", "_")

        joblib.dump(model, MODEL_DIR / f"{filename}.joblib")

    joblib.dump(
        best_model,
        MODEL_DIR / "best_hindi_fake_news_model.joblib"
    )

    report = {
        "task": "Hindi Fake News Detection",
        "best_model": best_name,
        "models": results,
        "test_evaluation": test_metrics
    }

    with open(
        MODEL_DIR / "hindi_fake_news_report.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4, ensure_ascii=False)

    print("\nBest Model:", best_name)
    print("Test Accuracy:", test_metrics["accuracy"])
    print("Test F1:", test_metrics["f1_macro"])
    print("\nHindi Fake News Training Completed!")


if __name__ == "__main__":
    main()