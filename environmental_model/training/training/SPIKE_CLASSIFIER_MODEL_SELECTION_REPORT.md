
# CropSentry AI
# Spike Classifier - Model Selection and Evaluation Report

## 1. Objective

The objective of the spike detection component is to identify
potential next-day soil moisture spike events.

A spike is defined as an increase in surface soil moisture
(0-7 cm layer) of at least 0.05 m³/m³ compared with the
current day's value.

The classifier is designed as a complementary component
alongside the continuous soil moisture regression model.

## 2. Model Architecture

Algorithm: Random Forest Classifier

Configuration:
- Number of estimators: 500
- Maximum features: sqrt
- Minimum samples per leaf: 3
- Class weighting: balanced_subsample
- Random state: 42

Input features: 14 environmental and soil moisture features.

The features include:
- Four soil moisture layers
- Temperature variables
- Relative humidity
- Wind speed
- Rainfall
- Seasonal sine and cosine features
- Two-day rainfall total
- One-day surface moisture change

The classifier predicts whether the next-day surface
soil moisture increase will meet the defined spike threshold.

## 3. Historical Walk-Forward Validation

Five expanding-window chronological validation folds
were evaluated from 2021 to 2025.

Combined results:
- Total predictions: 1,825
- Actual spike events: 47
- True positives: 21
- False positives: 31
- Missed spikes: 26
- True negatives: 1,747

At probability threshold 0.45:
- Precision: 40.38%
- Recall: 44.68%
- F1-score: 0.4242
- Average precision: 0.3691

The classifier detected 21 of 47 historical spike events.

The results indicate that spike detection remains challenging,
particularly because spike events are relatively rare.

## 4. Threshold Selection

Two leading thresholds were compared.

### Threshold 0.35
- Precision: 34.67%
- Recall: 55.32%
- F1-score: 0.4262
- False alerts: 49
- Detected spikes: 26

### Threshold 0.45
- Precision: 40.38%
- Recall: 44.68%
- F1-score: 0.4242
- False alerts: 31
- Detected spikes: 21

Threshold 0.35 provides higher recall but generates more
false alerts.

Threshold 0.45 provides higher precision and fewer
false alerts.

Year-wise comparison showed that threshold 0.45 had a
higher F1-score in four of the five evaluated years.
Threshold 0.35 performed better in 2024.

Decision:
Threshold 0.45 is retained as the leading experimental
operating threshold. It is not considered a universally
optimal or production-validated threshold.

## 5. Probability Calibration Experiment

Platt scaling using logistic regression was evaluated.

Overall raw probability results:
- F1-score: 0.4182
- Average precision: 0.3516
- Brier score: 0.0229
- Log loss: 0.0867

Overall calibrated probability results:
- F1-score: 0.0000 at threshold 0.45
- Average precision: 0.2711
- Brier score: 0.0223
- Log loss: 0.0945

Although the calibrated model showed a slightly lower
Brier score, it produced no positive predictions at
the existing 0.45 threshold.

The calibration mapping also varied across chronological
folds.

Decision:
The calibrated version is not selected for the current
alert configuration. The original Random Forest probability
outputs are retained as the experimental baseline.

## 6. Independent 2026 Evaluation

The classifier was also evaluated on 2026 data using
a model trained on historical data through 2025.

Results:
- Evaluation records: 318
- Actual spike events: 12
- Detected spikes: 5
- Missed spikes: 7
- False alerts: 3
- Precision: 62.5%
- Recall: 41.67%
- F1-score: 0.50
- Average precision: 0.5239

The classifier demonstrated some ability to identify
spike events in the 2026 evaluation period.

However, only 12 actual spike events were available.
The results must therefore be interpreted cautiously.

## 7. Limitations

1. Spike events are relatively rare compared with
   normal soil moisture changes.

2. The classifier misses a substantial number of
   actual spike events.

3. Performance varies between chronological years.

4. Probability calibration did not consistently improve
   the probability estimates or alert performance.

5. The environmental dataset uses ERA5-Land reanalysis
   data and is not independent field sensor ground truth.

6. The model requires additional evaluation using
   independent field observations before operational use.

## 8. Final Model Selection Decision

The original Random Forest classifier is retained as
an experimental spike detection component.

Selected experimental configuration:
- Algorithm: Random Forest Classifier
- Estimators: 500
- Probability threshold: 0.45
- Features: 14
- Calibration: Not selected

The classifier will complement the continuous
soil moisture regression model.

The regression model estimates the next-day soil
moisture value, while the classifier estimates whether
a significant increase may occur.

These two outputs provide complementary information.

## 9. Conclusion

The spike detection experiments demonstrate that
machine learning can identify some large soil moisture
increase events using historical environmental features.

Chronological validation, threshold comparison,
error investigation and probability calibration
were performed to examine model behaviour.

The original Random Forest classifier with a
0.45 experimental threshold is retained for further
integration and testing.

Further field validation and additional data collection
are required before treating the classifier as a
reliable operational early-warning system.

# CropSentry AI
# Spike Classifier - Model Selection and Evaluation Report

## 1. Objective

The objective of the spike detection component is to identify
potential next-day soil moisture spike events.

A spike is defined as an increase in surface soil moisture
(0-7 cm layer) of at least 0.05 m³/m³ compared with the
current day's value.

The classifier is designed as a complementary component
alongside the continuous soil moisture regression model.

## 2. Model Architecture

Algorithm: Random Forest Classifier

Configuration:
- Number of estimators: 500
- Maximum features: sqrt
- Minimum samples per leaf: 3
- Class weighting: balanced_subsample
- Random state: 42

Input features: 14 environmental and soil moisture features.

The features include:
- Four soil moisture layers
- Temperature variables
- Relative humidity
- Wind speed
- Rainfall
- Seasonal sine and cosine features
- Two-day rainfall total
- One-day surface moisture change

The classifier predicts whether the next-day surface
soil moisture increase will meet the defined spike threshold.

## 3. Historical Walk-Forward Validation

Five expanding-window chronological validation folds
were evaluated from 2021 to 2025.

Combined results:
- Total predictions: 1,825
- Actual spike events: 47
- True positives: 21
- False positives: 31
- Missed spikes: 26
- True negatives: 1,747

At probability threshold 0.45:
- Precision: 40.38%
- Recall: 44.68%
- F1-score: 0.4242
- Average precision: 0.3691

The classifier detected 21 of 47 historical spike events.

The results indicate that spike detection remains challenging,
particularly because spike events are relatively rare.

## 4. Threshold Selection

Two leading thresholds were compared.

### Threshold 0.35
- Precision: 34.67%
- Recall: 55.32%
- F1-score: 0.4262
- False alerts: 49
- Detected spikes: 26

### Threshold 0.45
- Precision: 40.38%
- Recall: 44.68%
- F1-score: 0.4242
- False alerts: 31
- Detected spikes: 21

Threshold 0.35 provides higher recall but generates more
false alerts.

Threshold 0.45 provides higher precision and fewer
false alerts.

Year-wise comparison showed that threshold 0.45 had a
higher F1-score in four of the five evaluated years.
Threshold 0.35 performed better in 2024.

Decision:
Threshold 0.45 is retained as the leading experimental
operating threshold. It is not considered a universally
optimal or production-validated threshold.

## 5. Probability Calibration Experiment

Platt scaling using logistic regression was evaluated.

Overall raw probability results:
- F1-score: 0.4182
- Average precision: 0.3516
- Brier score: 0.0229
- Log loss: 0.0867

Overall calibrated probability results:
- F1-score: 0.0000 at threshold 0.45
- Average precision: 0.2711
- Brier score: 0.0223
- Log loss: 0.0945

Although the calibrated model showed a slightly lower
Brier score, it produced no positive predictions at
the existing 0.45 threshold.

The calibration mapping also varied across chronological
folds.

Decision:
The calibrated version is not selected for the current
alert configuration. The original Random Forest probability
outputs are retained as the experimental baseline.

## 6. Independent 2026 Evaluation

The classifier was also evaluated on 2026 data using
a model trained on historical data through 2025.

Results:
- Evaluation records: 318
- Actual spike events: 12
- Detected spikes: 5
- Missed spikes: 7
- False alerts: 3
- Precision: 62.5%
- Recall: 41.67%
- F1-score: 0.50
- Average precision: 0.5239

The classifier demonstrated some ability to identify
spike events in the 2026 evaluation period.

However, only 12 actual spike events were available.
The results must therefore be interpreted cautiously.

## 7. Limitations

1. Spike events are relatively rare compared with
   normal soil moisture changes.

2. The classifier misses a substantial number of
   actual spike events.

3. Performance varies between chronological years.

4. Probability calibration did not consistently improve
   the probability estimates or alert performance.

5. The environmental dataset uses ERA5-Land reanalysis
   data and is not independent field sensor ground truth.

6. The model requires additional evaluation using
   independent field observations before operational use.

## 8. Final Model Selection Decision

The original Random Forest classifier is retained as
an experimental spike detection component.

Selected experimental configuration:
- Algorithm: Random Forest Classifier
- Estimators: 500
- Probability threshold: 0.45
- Features: 14
- Calibration: Not selected

The classifier will complement the continuous
soil moisture regression model.

The regression model estimates the next-day soil
moisture value, while the classifier estimates whether
a significant increase may occur.

These two outputs provide complementary information.

## 9. Conclusion

The spike detection experiments demonstrate that
machine learning can identify some large soil moisture
increase events using historical environmental features.

Chronological validation, threshold comparison,
error investigation and probability calibration
were performed to examine model behaviour.

The original Random Forest classifier with a
0.45 experimental threshold is retained for further
integration and testing.

Further field validation and additional data collection
are required before treating the classifier as a
reliable operational early-warning system.
