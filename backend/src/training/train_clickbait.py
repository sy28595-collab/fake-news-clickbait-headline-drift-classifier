"""
Clickbait Detection Model Training

Models:
1. Logistic Regression
2. Passive-Aggressive Classifier

Features:
- TF-IDF Vectorization
- Validation-based model selection
- Test evaluation
- Classification metrics
- Confusion matrices
- Model serialization using Joblib
"""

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
    roc_auc_score,
    classification_report,
    confusion_matrix,
)


# =====================================================
# 1. PROJECT PATHS
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATA_DIR = (
    PROJECT_ROOT
    / "backend"
    / "data"
    / "processed"
    / "model_datasets"
    / "clickbait"
)

MODEL_DIR = (
    PROJECT_ROOT
    / "backend"
    / "models"
    / "clickbait"
)

MODEL_DIR.mkdir(parents=True, exist_ok=True)


TRAIN_PATH = DATA_DIR / "train.csv"
VALIDATION_PATH = DATA_DIR / "validation.csv"
TEST_PATH = DATA_DIR / "test.csv"


# =====================================================
# 2. CONFIGURATION
# =====================================================

TEXT_COLUMN = "headline"
LABEL_COLUMN = "label"

RANDOM_STATE = 42

TFIDF_CONFIG = {
    "ngram_range": (1, 2),
    "max_features": 100000,
    "min_df": 2,
    "max_df": 0.95,
    "sublinear_tf": True,
    "strip_accents": "unicode",
    "dtype": "float32",
}


# =====================================================
# 3. LOAD DATASETS
# =====================================================

def load_dataset(path, dataset_name):

    if not path.exists():
        raise FileNotFoundError(
            f"{dataset_name} dataset not found: {path}"
        )

    df = pd.read_csv(path)

    required_columns = [TEXT_COLUMN, LABEL_COLUMN]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{dataset_name} missing columns: {missing_columns}"
        )

    df = df[[TEXT_COLUMN, LABEL_COLUMN]].copy()

    df[TEXT_COLUMN] = df[TEXT_COLUMN].fillna("").astype(str).str.strip()

    df = df[df[TEXT_COLUMN] != ""]

    if df[LABEL_COLUMN].isnull().any():
        raise ValueError(
            f"{dataset_name} contains missing labels."
        )

    return df


def load_all_datasets():

    print("\nLoading datasets...")

    train_df = load_dataset(TRAIN_PATH, "Training")
    val_df = load_dataset(VALIDATION_PATH, "Validation")
    test_df = load_dataset(TEST_PATH, "Testing")

    print("\nDataset sizes:")
    print(f"Training   : {len(train_df)}")
    print(f"Validation : {len(val_df)}")
    print(f"Testing    : {len(test_df)}")

    return train_df, val_df, test_df


# =====================================================
# 4. DATA PREPARATION
# =====================================================

def prepare_data(train_df, val_df, test_df):

    X_train = train_df[TEXT_COLUMN]
    y_train = train_df[LABEL_COLUMN]

    X_val = val_df[TEXT_COLUMN]
    y_val = val_df[LABEL_COLUMN]

    X_test = test_df[TEXT_COLUMN]
    y_test = test_df[LABEL_COLUMN]

    classes = sorted(y_train.unique().tolist())

    if len(classes) != 2:
        raise ValueError(
            f"Expected binary classification, found: {classes}"
        )

    for name, df in [
        ("Validation", val_df),
        ("Test", test_df),
    ]:

        if set(df[LABEL_COLUMN].unique()) != set(classes):
            raise ValueError(
                f"{name} labels do not match training labels."
            )

    print("\nTraining label distribution:")
    print(y_train.value_counts().sort_index())

    return X_train, y_train, X_val, y_val, X_test, y_test


# =====================================================
# 5. MODEL PIPELINES
# =====================================================

def create_models():

    models = {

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
                    random_state=RANDOM_STATE,
                )
            ),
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
                    validation_fraction=0.1,
                    n_iter_no_change=5,
                )
            ),
        ]),
    }

    return models


# =====================================================
# 6. MODEL EVALUATION
# =====================================================

def evaluate_model(model, X, y, dataset_name):

    predictions = model.predict(X)

    metrics = {

        "accuracy": float(
            accuracy_score(y, predictions)
        ),

        "precision_macro": float(
            precision_score(
                y,
                predictions,
                average="macro",
                zero_division=0,
            )
        ),

        "recall_macro": float(
            recall_score(
                y,
                predictions,
                average="macro",
                zero_division=0,
            )
        ),

        "f1_macro": float(
            f1_score(
                y,
                predictions,
                average="macro",
                zero_division=0,
            )
        ),

        "classification_report": classification_report(
            y,
            predictions,
            output_dict=True,
            zero_division=0,
        ),

        "confusion_matrix": confusion_matrix(
            y,
            predictions,
        ).tolist(),
    }

    # ROC-AUC is calculated when probability or
    # decision scores are available.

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

    print(f"\n{dataset_name} Evaluation")
    print("-" * 50)

    print(
        classification_report(
            y,
            predictions,
            zero_division=0,
        )
    )

    print("Confusion Matrix:")
    print(metrics["confusion_matrix"])

    return metrics


# =====================================================
# 7. TRAIN MODELS
# =====================================================

def train_models(
    models,
    X_train,
    y_train,
    X_val,
    y_val,
):

    results = {}

    trained_models = {}

    for model_name, model in models.items():

        print("\n" + "=" * 60)
        print(f"TRAINING: {model_name}")
        print("=" * 60)

        start_time = time.time()

        model.fit(X_train, y_train)

        training_time = time.time() - start_time

        print(
            f"\nTraining completed in "
            f"{training_time:.2f} seconds"
        )

        print("\nValidation Evaluation:")

        validation_metrics = evaluate_model(
            model,
            X_val,
            y_val,
            "Validation",
        )

        results[model_name] = {

            "training_time_seconds": round(
                training_time,
                2,
            ),

            "validation": validation_metrics,
        }

        trained_models[model_name] = model

    return trained_models, results


# =====================================================
# 8. SELECT BEST MODEL
# =====================================================

def select_best_model(results):

    best_model_name = max(
        results,
        key=lambda name: results[name]["validation"]["f1_macro"],
    )

    print("\n" + "=" * 60)
    print("MODEL COMPARISON")
    print("=" * 60)

    for name, result in results.items():

        metrics = result["validation"]

        print(f"\n{name}")

        print(
            f"Accuracy : {metrics['accuracy']:.4f}"
        )

        print(
            f"Precision: {metrics['precision_macro']:.4f}"
        )

        print(
            f"Recall   : {metrics['recall_macro']:.4f}"
        )

        print(
            f"F1 Score : {metrics['f1_macro']:.4f}"
        )

    print("\nBest Model:", best_model_name)

    return best_model_name


# =====================================================
# 9. SAVE MODELS
# =====================================================

def save_models(trained_models, best_model_name):

    for name, model in trained_models.items():

        filename = (
            name.lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        model_path = MODEL_DIR / f"{filename}.joblib"

        joblib.dump(model, model_path)

        print(f"\nSaved: {model_path}")

    best_model = trained_models[best_model_name]

    best_path = MODEL_DIR / "best_clickbait_model.joblib"

    joblib.dump(best_model, best_path)

    print(f"\nBest model saved: {best_path}")


# =====================================================
# 10. SAVE TRAINING REPORT
# =====================================================

def save_report(results, best_model_name, test_metrics):

    report = {

        "project": "Fake News and Clickbait Headline Drift Classifier",

        "task": "Clickbait Detection",

        "models": results,

        "best_model": best_model_name,

        "test_evaluation": test_metrics,

        "label_note": (
            "Numeric labels are preserved from the prepared "
            "dataset. Verify original source label semantics "
            "before presenting class names."
        ),

        "tfidf_configuration": {
            **TFIDF_CONFIG,
            "ngram_range": list(
                TFIDF_CONFIG["ngram_range"]
            ),
        },
    }

    report_path = (
        MODEL_DIR
        / "clickbait_training_report.json"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
        )

    print(f"\nTraining report saved: {report_path}")


# =====================================================
# 11. MAIN
# =====================================================

def main():

    print("\n")
    print("=" * 60)
    print("CLICKBAIT DETECTION MODEL TRAINING")
    print("=" * 60)

    # Load data
    train_df, val_df, test_df = load_all_datasets()

    # Prepare data
    (
        X_train,
        y_train,
        X_val,
        y_val,
        X_test,
        y_test,
    ) = prepare_data(
        train_df,
        val_df,
        test_df,
    )

    # Create models
    models = create_models()

    # Train models
    trained_models, results = train_models(
        models,
        X_train,
        y_train,
        X_val,
        y_val,
    )

    # Select best model using validation F1
    best_model_name = select_best_model(results)

    # Evaluate selected model on untouched test set
    print("\n" + "=" * 60)
    print("FINAL TEST EVALUATION")
    print("=" * 60)

    # Calibrate with stratified CV on training data only. The validation and
    # test splits are not used to fit the probability calibrator.
    from sklearn.calibration import CalibratedClassifierCV

    calibrated_model = CalibratedClassifierCV(
        estimator=trained_models[best_model_name],
        method="sigmoid",
        cv=5,
        ensemble=True,
    )
    calibrated_model.fit(X_train, y_train)
    trained_models[best_model_name] = calibrated_model
    best_model = calibrated_model

    test_metrics = evaluate_model(
        best_model,
        X_test,
        y_test,
        "Test",
    )

    # Save models
    save_models(
        trained_models,
        best_model_name,
    )

    # Save report
    save_report(
        results,
        best_model_name,
        test_metrics,
    )

    print("\n" + "=" * 60)
    print("TRAINING COMPLETED SUCCESSFULLY")
    print("=" * 60)

    print(f"\nBest Model: {best_model_name}")

    print(
        f"Test Accuracy: "
        f"{test_metrics['accuracy']:.4f}"
    )

    print(
        f"Test F1 Score: "
        f"{test_metrics['f1_macro']:.4f}"
    )


if __name__ == "__main__":
    main()