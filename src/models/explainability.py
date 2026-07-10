"""Model-agnostic feature explanations and clinical-language narratives."""

from __future__ import annotations

import numpy as np
import pandas as pd
import shap
from sklearn.inspection import permutation_importance
from sklearn.pipeline import Pipeline


def global_importance(model: Pipeline, x_data: pd.DataFrame,
                      y_data: pd.Series) -> pd.DataFrame:
    """Calculate model-agnostic permutation feature importance."""
    result = permutation_importance(model, x_data, y_data, scoring="roc_auc",
                                    n_repeats=5, random_state=42)
    return pd.DataFrame({
        "feature": x_data.columns,
        "importance": np.maximum(0, result.importances_mean),
        "uncertainty": result.importances_std,
    }).sort_values("importance", ascending=False)


def shap_importance(model: Pipeline, x_data: pd.DataFrame,
                    max_samples: int = 300) -> tuple[pd.DataFrame, shap.Explanation]:
    """Calculate SHAP values on the transformed feature space.

    The fitted preprocessing step is honoured, so explanations describe exactly the
    representation consumed by the selected estimator.
    """
    sample = x_data.sample(min(max_samples, len(x_data)), random_state=42)
    preprocessor = model.named_steps["preprocess"]
    estimator = model.named_steps["model"]
    transformed = preprocessor.transform(sample)
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    names = preprocessor.get_feature_names_out()
    explainer = shap.Explainer(estimator, transformed, feature_names=names)
    explanation = explainer(transformed)
    values = explanation.values
    if values.ndim == 3:
        values = values[:, :, -1]
    importance = pd.DataFrame({
        "feature": names,
        "mean_absolute_shap": np.abs(values).mean(axis=0),
    }).sort_values("mean_absolute_shap", ascending=False)
    return importance, explanation


def clinical_narrative(probability: float, contributing_features: list[str]) -> str:
    """Translate a risk probability and key drivers into decision-support text."""
    band = "high" if probability >= .65 else "moderate" if probability >= .35 else "low"
    drivers = ", ".join(feature.replace("_", " ") for feature in contributing_features[:3])
    return (
        f"This encounter has {band} estimated risk ({probability:.1%}). "
        f"The strongest model signals are {drivers or 'not available'}. "
        "Review these signals with the full clinical record before making care decisions."
    )
