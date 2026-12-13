
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error


# 1. تحديد مسارات المشروع
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_DIR / "data" / "raw" / "train.csv"
REPORTS_DIR = PROJECT_DIR / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# 2. قراءة البيانات
df = pd.read_csv(DATA_FILE)

required_columns = {"week", "num_orders"}
if not required_columns.issubset(df.columns):
    raise ValueError("الملف يجب أن يحتوي على week و num_orders")

df = df[["week", "num_orders"]].copy()
df["week"] = pd.to_numeric(df["week"], errors="coerce")
df["num_orders"] = pd.to_numeric(df["num_orders"], errors="coerce")
df = df.dropna()

# 3. تجميع إجمالي الطلب حسب الأسبوع
weekly = (
    df.groupby("week", as_index=False)["num_orders"]
    .sum()
    .sort_values("week")
    .reset_index(drop=True)
)


# 4. إنشاء خصائص من الطلب السابق
weekly["lag_1"] = weekly["num_orders"].shift(1)
weekly["lag_2"] = weekly["num_orders"].shift(2)
weekly["lag_4"] = weekly["num_orders"].shift(4)

weekly["rolling_mean_4"] = (
    weekly["num_orders"].shift(1).rolling(window=4).mean()
)

model_data = weekly.dropna().copy()

FEATURES = [
    "week",
    "lag_1",
    "lag_2",
    "lag_4",
    "rolling_mean_4"
]

X = model_data[FEATURES]
y = model_data["num_orders"]


# 5. تقسيم زمني: آخر 10 أسابيع للاختبار
test_size = 10

if len(model_data) <= test_size:
    raise ValueError("عدد الأسابيع غير كافٍ للتدريب والاختبار")

X_train = X.iloc[:-test_size]
X_test = X.iloc[-test_size:]

y_train = y.iloc[:-test_size]
y_test = y.iloc[-test_size:]


# 6. تدريب نموذج Ridge
ridge_model = make_pipeline(
    StandardScaler(),
    Ridge(alpha=1.0)
)

ridge_model.fit(X_train, y_train)
ridge_predictions = ridge_model.predict(X_test)


# 7. تدريب نموذج Random Forest
rf_model = RandomForestRegressor(
    n_estimators=200,
    max_depth=8,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train, y_train)
rf_predictions = rf_model.predict(X_test)


# 8. تقييم النماذج باستخدام MAE
ridge_mae = mean_absolute_error(y_test, ridge_predictions)
rf_mae = mean_absolute_error(y_test, rf_predictions)

results = pd.DataFrame({
    "Model": ["Ridge Regression", "Random Forest"],
    "MAE": [ridge_mae, rf_mae]
})

print("\nModel Evaluation:")
print(results.to_string(index=False))


# 9. حفظ توقعات فترة الاختبار
predictions = pd.DataFrame({
    "week": model_data["week"].iloc[-test_size:].values,
    "actual_orders": y_test.values,
    "ridge_prediction": ridge_predictions,
    "random_forest_prediction": rf_predictions
})

predictions.to_csv(
    REPORTS_DIR / "forecast_test_predictions.csv",
    index=False
)

results.to_csv(
    REPORTS_DIR / "forecast_model_comparison.csv",
    index=False
)


# 10. رسم القيم الفعلية والمتوقعة
plt.figure(figsize=(11, 6))

plt.plot(
    predictions["week"],
    predictions["actual_orders"],
    marker="o",
    label="Actual Demand"
)

plt.plot(
    predictions["week"],
    predictions["ridge_prediction"],
    marker="o",
    label="Ridge Prediction"
)

plt.plot(
    predictions["week"],
    predictions["random_forest_prediction"],
    marker="o",
    label="Random Forest Prediction"
)

plt.xlabel("Week")
plt.ylabel("Total Orders")
plt.title("Actual vs Predicted Weekly Demand")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    REPORTS_DIR / "forecast_comparison.png",
    dpi=150
)

plt.close()


# 11. إعادة تدريب النموذجين على كامل البيانات
# للتنبؤ بالأسبوع التالي
ridge_model.fit(X, y)
rf_model.fit(X, y)

last_values = weekly["num_orders"].tail(4).tolist()
next_week = weekly["week"].max() + 1

next_features = pd.DataFrame([{
    "week": next_week,
    "lag_1": last_values[-1],
    "lag_2": last_values[-2],
    "lag_4": last_values[-4],
    "rolling_mean_4": sum(last_values) / 4
}])[FEATURES]

next_forecast = pd.DataFrame({
    "week": [next_week],
    "ridge_prediction": ridge_model.predict(next_features),
    "random_forest_prediction": rf_model.predict(next_features)
})

next_forecast.to_csv(
    REPORTS_DIR / "next_week_forecast.csv",
    index=False
)

print("\nNext Week Forecast:")
print(next_forecast.to_string(index=False))

print("\nForecast files saved in:", REPORTS_DIR)
