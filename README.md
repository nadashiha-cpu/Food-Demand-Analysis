# تحليل طلب الوجبات
ضع الملفات الأصلية في `data/raw` محليًا فقط. من جذر المستودع نفّذ:

```bash
pip install -r requirements.txt
python notebooks/validate_data.py data/raw
python notebooks/analysis.py
```

التقرير في `reports/report.md`، والرسوم وجداول النتائج في `reports`. يمكن تشغيل الدفتر كذلك إذا كان مسار العمل جذر المستودع. لا تنشر البيانات الخام. قبل التسليم انشر المستودع العام وأكمل سجل اختبارات Copilot الفعلية.
## Weekly Demand Forecasting

### Objective
The forecasting experiment aims to predict the total weekly food demand using historical order data. Demand is aggregated across all meals and fulfillment centers.

### Data Preparation
- The `week` and `num_orders` columns are selected.
- Total orders are aggregated by week.
- Lag features are created using previous observations:
  - `lag_1`: Previous observation's demand.
  - `lag_2`: Demand from two observations earlier.
  - `lag_4`: Demand from four observations earlier.
  - `rolling_mean_4`: Average demand over the previous four observations.

### Models
Two regression models are compared:

1. **Ridge Regression**
   - Uses feature standardization through `StandardScaler`.
   - Uses `Ridge(alpha=1.0)`.

2. **Random Forest Regression**
   - Uses 200 trees.
   - Maximum tree depth: 8.
   - Random state: 42.

### Evaluation Method
- The data is split chronologically.
- The last 10 weekly observations are used for testing.
- The earlier observations are used for training.
- Model performance is measured using Mean Absolute Error (MAE).

### Results

| Model | MAE |
|---|---:|
| Ridge Regression | 114,020.14 |
| Random Forest | 148,257.20 |

Ridge Regression achieved a lower MAE than Random Forest in this experiment.

### Next Week Forecast

The models were retrained using all available observations to estimate demand for week 146.

| Model | Forecasted Orders |
|---|---:|
| Ridge Regression | 793,313 |
| Random Forest | 739,174 |

These values are model estimates, not observed demand.

### Limitations
- The experiment predicts total weekly demand, not demand for individual meals or fulfillment centers.
- Evaluation uses only the last 10 observations.
- Test predictions use actual demand from preceding observations, including earlier test weeks. Therefore, this is a rolling one-step-ahead evaluation, not a fixed 10-week-ahead forecast.
- Missing or non-consecutive weeks can affect lag features and must be checked.
- The models have not yet been validated across multiple rolling test periods.
- Forecast accuracy should be improved and monitored before using the predictions for operational inventory decisions.

### Output Files
- `forecast_test_predictions.csv`: Actual and predicted demand for the test period.
- `forecast_model_comparison.csv`: MAE comparison between models.
- `forecast_comparison.png`: Actual versus predicted weekly demand chart.
- `next_week_forecast.csv`: Forecast estimates for week 146.

### How to Run

Place the original dataset locally in `data/raw/train.csv`, then run:

```bash
python notebooks/forecasting.py
```

The generated forecasting outputs are saved in the `reports` directory.

**Note:** Raw datasets are excluded from the public repository.