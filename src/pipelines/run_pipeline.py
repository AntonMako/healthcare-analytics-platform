"""Bootstrap data, validate contracts, engineer features, and train models."""

from __future__ import annotations

import json
import logging

from src.config import get_settings
from src.data.loader import HealthcareDataLoader
from src.data.validation import DataValidator
from src.features.builders import FeatureBuilder
from src.models.training import ClassificationTrainer
from src.utils.logging import configure_logging

LOGGER = logging.getLogger(__name__)


def run() -> dict[str, object]:
    """Execute the complete local data and model pipeline."""
    settings = get_settings()
    configure_logging(settings.log_level)
    tables = HealthcareDataLoader().bootstrap()
    validator = DataValidator()
    quality = {
        name: validator.validate(name, frame)
        for name, frame in tables.items() if name in {"patients", "admissions", "appointments"}
    }
    trainer = ClassificationTrainer()
    readmission = trainer.train(
        FeatureBuilder.readmission(tables["admissions"], tables["patients"]),
        "readmitted_30d",
    )
    no_show = trainer.train(
        FeatureBuilder.no_show(tables["appointments"], tables["patients"]), "no_show"
    )
    trainer.save(readmission, settings.model_dir / "readmission.joblib")
    trainer.save(no_show, settings.model_dir / "no_show.joblib")
    quality_path = settings.data_dir / "processed" / "quality_report.json"
    quality_path.write_text(json.dumps(quality, indent=2), encoding="utf-8")
    result = {"quality": quality, "readmission": readmission.metrics,
              "no_show": no_show.metrics}
    LOGGER.info("Pipeline complete")
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))

