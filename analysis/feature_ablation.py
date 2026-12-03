"""Feature-engineering ablation (side quest D11).

Question: how much do the engineered features (rolling means,
std, trend, day-of-week, price, category, channel shares) help
the forecast, compared with lag features alone?

Method: same time-based split and same model (Ridge, alpha=1.0)
as analysis/forecast_model.py, trained once on the full feature
set and once on lag-only features (lag1, lag7), then compared on
the same test set (MAE, RMSE, R2). Output:
outputs/feature_ablation.json. All figures are dummy.
Run from the repo root:
  python analysis/feature_ablation.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from analysis.forecast_model import (
    FEATURES,
    PRODUCTS,
    SALES,
    TEST_START,
    TRAIN_END,
    build_daily,
    build_samples,
    evaluate,
)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "outputs", "feature_ablation.json")
LAG_ONLY = ["lag1", "lag7"]


def main():
    prod = pd.read_csv(PRODUCTS)
    sales = pd.read_csv(SALES, parse_dates=["date_dummy"])
    daily = build_daily(sales)
    samples, _, _, _, _, _ = build_samples(daily, prod)
    train = samples[samples["date"] <= TRAIN_END]
    test = samples[samples["date"] >= TEST_START]
    y_train, y_test = train["target_next_7d"], test["target_next_7d"]

    results = {}
    for name, feats in [("full_features", FEATURES), ("lag_only", LAG_ONLY)]:
        model = Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=1.0))])
        model.fit(train[feats], y_train)
        row = evaluate(f"Ridge ({name})", y_test, model.predict(test[feats]))
        row["n_features"] = len(feats)
        row["features"] = feats
        results[name] = row

    full_mae = results["full_features"]["mae"]
    lag_mae = results["lag_only"]["mae"]
    result = {
        "data_label": "dummy",
        "task": "Ridge forecast ablation: full engineered features vs lag-only",
        "split": (
            "Same time-based split as forecast_model.py: train up to "
            "2026-05-16, test from 2026-05-23."
        ),
        "results": results,
        "conclusion": (
            f"Full features MAE {full_mae} vs lag-only MAE {lag_mae} "
            f"(delta {round(lag_mae - full_mae, 4)}). "
            + (
                "The engineered features (rolling means, std, trend, "
                "day-of-week, price, category, channel shares) improve "
                "the forecast on this dummy test set."
                if full_mae < lag_mae
                else "The engineered features do not improve the forecast "
                "on this dummy test set; the lag features carry most of "
                "the signal."
            )
        ),
        "limitation": (
            "Dummy data only, one model (Ridge) and one split, so this "
            "is a pipeline demo of the ablation method, not a general "
            "claim about feature engineering."
        ),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
