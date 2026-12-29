# Delay classification model card

**Purpose:** Demonstrate pre-departure classification of arrival delays >=15 minutes among operated non-diverted flights with observed arrival delay. This conditions on eventual eligibility and is not a cancellation model or safety decision tool.

**Training evidence:** SIMULATED — seeded fictional 2023–2025 operators/routes, not real airline performance. Scheduled departure minus 2 hours (static schedule inputs only): carrier, origin, destination, scheduled local hour, weekday, month and distance. No actual departure/arrival, elapsed time, causes or target-derived features. One-hot encoders/scaling fit on the training block only.

**Development:** 22,480 eligible training rows Jan 1 2023–Feb 5 2025; 4,830 validation rows Feb 6–Jul 19 2025; 4,840 held-out rows Jul 20–Dec 31 2025. Compared logistic regression with histogram gradient boosting (validation PR AUC 0.3087 and 0.3293 respectively); selected histogram gradient boosting. Selected classification threshold 0.22 by maximum validation F1. Constant training base-rate benchmark is 0.2496.

**Held-out results:** PR AUC 0.3899 vs baseline 0.2504, ROC AUC 0.6594 vs baseline 0.5000, precision 0.3358, recall 0.6848, F1 0.4506 vs baseline 0.4005, Brier 0.1762 vs baseline 0.1877. Confusion matrix (TN, FP, FN, TP): 1986, 1642, 382, 830.

Only scored test rows are exported; use the risk threshold selector in the separate offline demo. The serialized artifact is `models/artifacts/delay.joblib`; load only from trusted project builds. `models/metrics/delay.json` is machine-readable evidence. Synthetic data does not demonstrate generalization to real airline operations. Sparse cohorts and subgroup validation require appropriate real operational histories and an independent test period before any actual application.
