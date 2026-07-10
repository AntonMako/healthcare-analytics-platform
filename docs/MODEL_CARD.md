# Model Card

## Readmission and appointment models

The training pipeline compares logistic regression, decision tree, random forest, and
gradient boosting using cross-validated ROC AUC, then evaluates the winner on a stratified
holdout with ROC AUC, precision, recall, F1, and accuracy.

## Intended use

Demonstration and analytics prototyping only. Outputs are human-reviewed decision support,
not diagnoses or treatment recommendations.

## Limitations

Training data are synthetic and do not represent any local population. Performance,
calibration, subgroup fairness, clinical utility, drift, and workflow effects must be
validated prospectively before operational use. Apparent feature importance is not causal.

## Monitoring requirements

Monitor schema quality, missingness, discrimination, calibration, alert volumes, subgroup
performance, drift, overrides, and adverse workflow outcomes. Define retraining and rollback
thresholds before release.

