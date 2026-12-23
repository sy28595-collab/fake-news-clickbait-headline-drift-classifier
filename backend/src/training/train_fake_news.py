import json
import time
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.linear_model import PassiveAggressiveClassifier
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    roc_auc_score,
)


# ==========================================
# 1. PATH CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = (
    PROJECT_ROOT
    / "backend"
    / "data"
    / "processed"
    / "model_datasets"
    / "fake_news"
    / "english"
)

MODEL_DIR = (
    PROJECT_ROOT
    / "backend"
    / "models"
    / "fake_news"
)

MODEL_DIR.mkdir(parents=True, exist_ok=True)

TRAIN_PATH = DATA_DIR / "train.csv"
VALIDATION_PATH = DATA_DIR / "validation.csv"
TEST_PATH = DATA_DIR / "test.csv"


# ==========================================
# 2. CONFIGURATION
# ==========================================

RANDOM_STATE = 42

TFIDF_CONFIG = {
    "ngram_range": (1, 2),
    "max_features": 150000,
    "min_df": 2,
    "max_df": 0.98,
    "sublinear_tf": True,
    "strip_accents": "unicode",
    "dtype": "float32",
}


# ==========================================
# 3. LOAD DATA
# ==========================================

def load_dataset(path, name):

    if not path.exists():
        raise FileNotFoundError(
            f"{name} dataset not found: {path}"
        )

    df = pd.read_csv(path, low_memory=False)

    required = ["headline", "article", "label"]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{name} missing columns: {missing}"
        )

    df = df[required].copy()

    df["headline"] = (
        df["headline"].fillna("").astype(str).str.strip()
    )

    df["article"] = (
        df["article"].fillna("").astype(str).str.strip()
    )

    df["label"] = pd.to_numeric(
        df["label"], errors="coerce"
    )

    df = df.dropna(subset=["label"])

    df["label"] = df["label"].astype(int)

    df = df[
        (df["headline"] != "") |
        (df["article"] != "")
    ]

    if set(df["label"].unique()) != {0, 1}:
        raise ValueError(
            f"{name} must contain labels 0 and 1."
        )

    # Combine headline and article.
    df["text"] = (
        "Headline: "
        + df["headline"]
        + " Article: "
        + df["article"]
    )

    return df


def load_all_datasets():

    print("\nLoading Fake News datasets...")

    train = load_dataset(TRAIN_PATH, "Training")
    validation = load_dataset(
        VALIDATION_PATH, "Validation"
    )
    test = load_dataset(TEST_PATH, "Testing")

    for name, df in [
        ("Train", train),
        ("Validation", validation),
        ("Test", test),
    ]:
        print(f"{name}: {len(df)} rows")
        print(df["label"].value_counts().sort_index())

    return train, validation, test


# ==========================================
# 4. CREATE MODELS
# ==========================================

def create_models():

    return {

        "Logistic Regression": Pipeline([
            (
                "tfidf",
                TfidfVectorizer(**TFIDF_CONFIG)
            ),
            (
                "classifier",
                LogisticRegression(
                    C=1.0,
                    max_iter=2000,
                    random_state=RANDOM_STATE
                )
            )
        ]),

        "Passive-Aggressive": Pipeline([
            (
                "tfidf",
                TfidfVectorizer(**TFIDF_CONFIG)
            ),
            (
                "classifier",
                PassiveAggressiveClassifier(
                    C=1.0,
                    max_iter=2000,
                    random_state=RANDOM_STATE,
                    early_stopping=True,
                    validation_fraction=0.1
                )
            )
        ])
    }


# ==========================================
# 5. EVALUATION
# ==========================================

def evaluate_model(model, X, y, name):

    predictions = model.predict(X)

    metrics = {
        "accuracy": float(
            accuracy_score(y, predictions)
        ),

        "precision_macro": float(
            precision_score(
                y, predictions,
                average="macro",
                zero_division=0
            )
        ),

        "recall_macro": float(
            recall_score(
                y, predictions,
                average="macro",
                zero_division=0
            )
        ),

        "f1_macro": float(
            f1_score(
                y, predictions,
                average="macro",
                zero_division=0
            )
        ),

        "classification_report": classification_report(
            y,
            predictions,
            output_dict=True,
            zero_division=0
        ),

        "confusion_matrix": confusion_matrix(
            y, predictions
        ).tolist()
    }

    if hasattr(model, "predict_proba"):

        scores = model.predict_proba(X)[:, 1]

        metrics["roc_auc"] = float(
            roc_auc_score(y, scores)
        )

    elif hasattr(model, "decision_function"):

        scores = model.decision_function(X)

        metrics["roc_auc"] = float(
            roc_auc_score(y, scores)
        )

    print(f"\n{name} Results")
    print("-" * 45)

    print(classification_report(
        y, predictions, zero_division=0
    ))

    print("Confusion Matrix:")
    print(metrics["confusion_matrix"])

    return metrics


# ==========================================
# 6. TRAIN MODELS
# ==========================================

def train_models(train, validation):

    X_train = train["text"]
    y_train = train["label"]

    X_val = validation["text"]
    y_val = validation["label"]

    models = create_models()

    trained_models = {}
    results = {}

    for name, model in models.items():

        print("\n" + "=" * 55)
        print(f"Training: {name}")
        print("=" * 55)

        start = time.time()

        model.fit(X_train, y_train)

        elapsed = time.time() - start

        metrics = evaluate_model(
            model,
            X_val,
            y_val,
            f"{name} Validation"
        )

        trained_models[name] = model

        results[name] = {
            "training_time_seconds": round(
                elapsed, 2
            ),
            "validation": metrics
        }

    return trained_models, results


# ==========================================
# 7. SELECT BEST MODEL
# ==========================================

def select_best_model(results):

    best_name = max(
        results,
        key=lambda name: (
            results[name]["validation"]["f1_macro"]
        )
    )

    print("\nBest Model:", best_name)

    return best_name


# ==========================================
# 8. SAVE MODELS AND REPORT
# ==========================================

def save_artifacts(
    trained_models,
    best_name,
    results,
    test_metrics
):

    for name, model in trained_models.items():

        filename = (
            name.lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        path = MODEL_DIR / f"{filename}.joblib"

        joblib.dump(model, path)

        print("Saved:", path)

    best_model = trained_models[best_name]

    best_path = (
        MODEL_DIR / "best_fake_news_model.joblib"
    )

    joblib.dump(best_model, best_path)

    report = {
        "task": "Fake News Detection",
        "best_model": best_name,
        "models": results,
        "test_evaluation": test_metrics,
        "label_mapping": {
            "0": "Fake",
            "1": "Real"
        },
        "input_features": [
            "headline",
            "article"
        ],
        "tfidf_configuration": {
            **TFIDF_CONFIG,
            "ngram_range": list(
                TFIDF_CONFIG["ngram_range"]
            )
        }
    }

    report_path = (
        MODEL_DIR / "fake_news_training_report.json"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\nBest model saved:", best_path)
    print("Training report saved:", report_path)


# ==========================================
# 9. MAIN
# ==========================================

def main():

    print("\nFAKE NEWS DETECTION TRAINING")
    print("=" * 55)

    train, validation, test = load_all_datasets()

    trained_models, results = train_models(
        train,
        validation
    )

    best_name = select_best_model(results)

    print("\nFINAL TEST EVALUATION")
    print("=" * 55)

    # Calibrate the selected classifier with stratified CV on the training split.
    # Validation and test splits remain outside calibration fitting.
    from sklearn.calibration import CalibratedClassifierCV

    best_model = trained_models[best_name]

    calibrated_model = CalibratedClassifierCV(
        estimator=best_model,
        method="sigmoid",
        cv=5,
        ensemble=True,
    )
    calibrated_model.fit(train["text"], train["label"])
    trained_models[best_name] = calibrated_model
    best_model = calibrated_model

    test_metrics = evaluate_model(
        best_model,
        test["text"],
        test["label"],
        "Test"
    )

    save_artifacts(
        trained_models,
        best_name,
        results,
        test_metrics
    )

    print("\nTRAINING COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()