"""Optional gradient-boosting backends and Optuna optimisation."""

from __future__ import annotations

import importlib
import logging
from typing import Any

LOGGER = logging.getLogger(__name__)


def extended_classifiers(random_state: int = 42) -> dict[str, Any]:
    """Return installed XGBoost, LightGBM, and CatBoost classifiers."""
    candidates: dict[str, Any] = {}
    specifications = {
        "xgboost": ("xgboost", "XGBClassifier", {
            "n_estimators": 250, "max_depth": 5, "learning_rate": .05,
            "eval_metric": "logloss", "random_state": random_state, "n_jobs": -1,
        }),
        "lightgbm": ("lightgbm", "LGBMClassifier", {
            "n_estimators": 250, "learning_rate": .05,
            "random_state": random_state, "verbosity": -1, "n_jobs": -1,
        }),
        "catboost": ("catboost", "CatBoostClassifier", {
            "iterations": 250, "depth": 6, "learning_rate": .05,
            "random_seed": random_state, "verbose": False,
        }),
    }
    for name, (module_name, class_name, parameters) in specifications.items():
        try:
            estimator = getattr(importlib.import_module(module_name), class_name)
            candidates[name] = estimator(**parameters)
        except ImportError:
            LOGGER.info("Optional backend %s is not installed", name)
    return candidates


def optimise_random_forest(x_data: Any, y_data: Any, trials: int = 20) -> dict[str, int]:
    """Use Optuna to tune a random forest search space when installed."""
    try:
        import optuna
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.model_selection import cross_val_score
    except ImportError as exc:
        raise RuntimeError("Install requirements-ml-extended.txt for Optuna") from exc

    def objective(trial: Any) -> float:
        model = RandomForestClassifier(
            n_estimators=trial.suggest_int("n_estimators", 100, 500),
            max_depth=trial.suggest_int("max_depth", 3, 16),
            min_samples_leaf=trial.suggest_int("min_samples_leaf", 1, 12),
            class_weight="balanced", random_state=42, n_jobs=-1,
        )
        return float(cross_val_score(model, x_data, y_data, cv=3, scoring="roc_auc").mean())

    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=trials)
    return {key: int(value) for key, value in study.best_params.items()}

