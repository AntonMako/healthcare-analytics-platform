"""Model comparison, evaluation, persistence, and inference."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class TrainedModel:
    """A fitted pipeline plus validated evaluation metadata."""

    pipeline: Pipeline
    metrics: dict[str, float]
    feature_columns: list[str]
    target: str


class ClassificationTrainer:
    """Compare standard classifiers and select by cross-validated ROC AUC."""

    def __init__(self, random_state: int = 42) -> None:
        self.random_state = random_state

    def train(self, frame: pd.DataFrame, target: str) -> TrainedModel:
        """Train candidate models and return the best validated pipeline."""
        if target not in frame or frame[target].nunique() < 2:
            raise ValueError(f"Target {target!r} must contain two classes")
        x_data = frame.drop(columns=[target])
        y_data = frame[target].astype(int)
        numeric = x_data.select_dtypes(include=np.number).columns.tolist()
        categorical = [column for column in x_data if column not in numeric]
        preprocessing = ColumnTransformer([
            ("numeric", Pipeline([("impute", SimpleImputer(strategy="median")),
                                  ("scale", StandardScaler())]), numeric),
            ("categorical", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                                      ("encode", OneHotEncoder(handle_unknown="ignore"))]), categorical),
        ])
        candidates = {
            "logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
            "decision_tree": DecisionTreeClassifier(max_depth=8, class_weight="balanced",
                                                     random_state=self.random_state),
            "random_forest": RandomForestClassifier(n_estimators=180, min_samples_leaf=4,
                                                     class_weight="balanced",
                                                     random_state=self.random_state, n_jobs=-1),
            "gradient_boosting": GradientBoostingClassifier(random_state=self.random_state),
        }
        x_train, x_test, y_train, y_test = train_test_split(
            x_data, y_data, test_size=.2, stratify=y_data, random_state=self.random_state
        )
        best_name, best_score, best_pipeline = "", -1.0, None
        for name, estimator in candidates.items():
            pipeline = Pipeline([("preprocess", preprocessing), ("model", estimator)])
            score = float(cross_val_score(pipeline, x_train, y_train, cv=3,
                                          scoring="roc_auc").mean())
            LOGGER.info("%s cross-validated ROC AUC: %.3f", name, score)
            if score > best_score:
                best_name, best_score, best_pipeline = name, score, pipeline
        assert best_pipeline is not None
        best_pipeline.fit(x_train, y_train)
        probability = best_pipeline.predict_proba(x_test)[:, 1]
        prediction = (probability >= .5).astype(int)
        metrics = {
            "model": best_name,
            "cross_validated_roc_auc": best_score,
            "roc_auc": float(roc_auc_score(y_test, probability)),
            "precision": float(precision_score(y_test, prediction, zero_division=0)),
            "recall": float(recall_score(y_test, prediction, zero_division=0)),
            "f1": float(f1_score(y_test, prediction, zero_division=0)),
            "accuracy": float(accuracy_score(y_test, prediction)),
        }
        return TrainedModel(best_pipeline, metrics, list(x_data.columns), target)

    @staticmethod
    def save(model: TrainedModel, path: Path) -> None:
        """Persist a fitted pipeline and adjacent human-readable metadata."""
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model.pipeline, path)
        path.with_suffix(".json").write_text(json.dumps({
            "metrics": model.metrics, "feature_columns": model.feature_columns,
            "target": model.target,
        }, indent=2), encoding="utf-8")


class Predictor:
    """Load a persisted classification pipeline and produce calibrated risk."""

    def __init__(self, model_path: Path) -> None:
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        self.pipeline: Pipeline = joblib.load(model_path)

    def predict(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Return class probability, band, and plain-language interpretation."""
        probabilities = self.pipeline.predict_proba(pd.DataFrame(records))[:, 1]
        output = []
        for probability in probabilities:
            band = "high" if probability >= .65 else "moderate" if probability >= .35 else "low"
            output.append({
                "probability": round(float(probability), 4),
                "risk_band": band,
                "interpretation": (
                    f"Estimated risk is {probability:.1%} ({band}). "
                    "Use alongside clinical assessment; this is decision support, not a diagnosis."
                ),
            })
        return output

