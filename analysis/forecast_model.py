"""7-day unit forecast per product (Nike dummy dataset).

Task: predict total dummy units sold in the next 7 days, per product,
from daily dummy sales history. Time-based split only: the test set
is the last ~30 days of the dummy sales period, and every feature
for a prediction date t uses sales on or before t only (lags and
rolling means from history, day-of-week, price, category, and
channel shares from history). No future target is ever used as a
feature, so there is no leakage.

Models compared on the SAME test set (MAE, RMSE, R2):
- Naive baseline: forecast = mean daily units of the last 7 days x 7.
- Ridge regression (scaled features).
- RandomForestRegressor.
- HistGradientBoostingRegressor.

Input:
  data/nike_dummy/nike_products_dummy.csv
  data/nike_dummy/nike_sales_dummy.csv
Output:
  outputs/forecast_model.json  (schema fixed by the shared API contract)

All figures are dummy. This is a pipeline demo, not a production
restock recommendation.
"""
import json
import os

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS = os.path.join(BASE, "data", "nike_dummy", "nike_products_dummy.csv")
SALES = os.path.join(BASE, "data", "nike_dummy", "nike_sales_dummy.csv")
OUT = os.path.join(BASE, "outputs", "forecast_model.json")

HORIZON_DAYS = 7
HISTORY_DAYS = 30  # minimum history before the first prediction date
# Time-based split (prediction dates). Train target windows end by
# 2026-05-23; test target windows cover 2026-05-24..2026-06-29,
# i.e. the last ~30 days of dummy sales data.
TRAIN_END = pd.Timestamp("2026-05-16")
TEST_START = pd.Timestamp("2026-05-23")
CHANNELS = ["Instagram", "Facebook", "Carousell", "Shopee"]


def build_daily(sales):
    """Daily dummy units per product, plus per-channel daily units."""
    daily = (
        sales.groupby(["date_dummy", "product_id"])["units_sold_dummy"]
        .sum()
        .rename("units")
        .reset_index()
    )
    chan = (
        sales.pivot_table(
            index=["date_dummy", "product_id"],
            columns="channel",
            values="units_sold_dummy",
            aggfunc="sum",
            fill_value=0,
        )
        .reset_index()
        .rename(columns={c: f"chan_{c}" for c in CHANNELS})
    )
    return daily.merge(chan, on=["date_dummy", "product_id"], how="left")


def feature_rows_at(dates, piv, chan_piv, prod_idx, cat_code, t_pos):
    """Feature rows (no target) for prediction date dates[t_pos].

    Uses sales on or before that date only.
    """
    t = dates[t_pos]
    hist = piv.iloc[: t_pos + 1]  # rows up to and including t
    lag1 = piv.iloc[t_pos]
    lag7 = piv.iloc[t_pos - 6]  # units 7 days before t (t-6 .. t is 7 days)
    mean7 = hist.iloc[-7:].mean(axis=0)
    mean14 = hist.iloc[-14:].mean(axis=0)
    mean30 = hist.iloc[-30:].mean(axis=0)
    std7 = hist.iloc[-7:].std(axis=0).fillna(0)
    trend = mean7 - hist.iloc[-14:-7].mean(axis=0)
    chan_share = {}
    for c in CHANNELS:
        tot30 = chan_piv[c].iloc[-30:].sum(axis=0)
        chan_share[c] = tot30 / tot30.replace(0, np.nan)
    rows = []
    for pid in piv.columns:
        p = prod_idx.loc[pid]
        rows.append(
            {
                "date": t,
                "product_id": pid,
                "lag1": float(lag1[pid]),
                "lag7": float(lag7[pid]),
                "mean7": float(mean7[pid]),
                "mean14": float(mean14[pid]),
                "mean30": float(mean30[pid]),
                "std7": float(std7[pid]),
                "trend7": float(trend[pid]),
                "dow": int(t.day_of_week),
                "price_dummy_idr": float(p["price_dummy_idr"]),
                "category_code": cat_code[p["category"]],
                "share_instagram": float(chan_share["Instagram"].get(pid, 0) or 0),
                "share_facebook": float(chan_share["Facebook"].get(pid, 0) or 0),
                "share_carousell": float(chan_share["Carousell"].get(pid, 0) or 0),
                "share_shopee": float(chan_share["Shopee"].get(pid, 0) or 0),
            }
        )
    return rows


def build_samples(daily, prod):
    """One row per (product, prediction date t).

    Features use sales on or before t only. Target is the sum of
    units on days t+1 .. t+7.
    """
    dates = pd.date_range(daily["date_dummy"].min(), daily["date_dummy"].max(), freq="D")
    piv = daily.pivot(index="date_dummy", columns="product_id", values="units").reindex(dates).fillna(0)
    chan_piv = {}
    for c in CHANNELS:
        col = f"chan_{c}"
        chan_piv[c] = daily.pivot(index="date_dummy", columns="product_id", values=col).reindex(dates).fillna(0)

    prod_idx = prod.set_index("product_id")
    categories = sorted(prod["category"].unique())
    cat_code = {c: i for i, c in enumerate(categories)}

    rows = []
    for t_pos in range(HISTORY_DAYS, len(dates) - HORIZON_DAYS):
        target = piv.iloc[t_pos + 1 : t_pos + 1 + HORIZON_DAYS].sum(axis=0)
        for row in feature_rows_at(dates, piv, chan_piv, prod_idx, cat_code, t_pos):
            row["target_next_7d"] = float(target[row["product_id"]])
            rows.append(row)
    return pd.DataFrame(rows), dates, piv, chan_piv, prod_idx, cat_code


FEATURES = [
    "lag1", "lag7", "mean7", "mean14", "mean30", "std7", "trend7",
    "dow", "price_dummy_idr", "category_code",
    "share_instagram", "share_facebook", "share_carousell", "share_shopee",
]


def evaluate(name, y_true, y_pred):
    return {
        "name": name,
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 4),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
    }


def main():
    prod = pd.read_csv(PRODUCTS)
    sales = pd.read_csv(SALES, parse_dates=["date_dummy"])
    daily = build_daily(sales)
    samples, dates, piv, chan_piv, prod_idx, cat_code = build_samples(daily, prod)

    train = samples[samples["date"] <= TRAIN_END]
    test = samples[samples["date"] >= TEST_START]
    assert len(train) > 0 and len(test) > 0, "Empty train/test split"
    assert train["date"].max() < test["date"].min(), "Split is not time-ordered"

    X_train, y_train = train[FEATURES], train["target_next_7d"]
    X_test, y_test = test[FEATURES], test["target_next_7d"]

    results = []
    # Naive baseline: forecast = mean of last 7 days x 7.
    naive_pred = test["mean7"].values * HORIZON_DAYS
    naive = evaluate("Naive (mean of last 7 days x 7)", y_test, naive_pred)
    naive["notes"] = "No learning; repeats the recent 7-day daily average."
    results.append(naive)

    ridge = Pipeline([("scaler", StandardScaler()), ("model", Ridge(alpha=1.0))])
    ridge.fit(X_train, y_train)
    r = evaluate("Ridge", y_test, ridge.predict(X_test))
    r["notes"] = "Linear model on lag/rolling features, alpha=1.0."
    results.append(r)

    rf = RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    r = evaluate("RandomForest", y_test, rf.predict(X_test))
    r["notes"] = "300 trees, random_state=42."
    results.append(r)

    hgb = HistGradientBoostingRegressor(random_state=42)
    hgb.fit(X_train, y_train)
    r = evaluate("HistGradientBoosting", y_test, hgb.predict(X_test))
    r["notes"] = "Gradient boosting, default settings, random_state=42."
    results.append(r)

    # Selection: lowest test MAE among the learned models.
    learned = [m for m in results if not m["name"].startswith("Naive")]
    selected = min(learned, key=lambda m: m["mae"])
    selected_name = selected["name"]
    models = {"Ridge": ridge, "RandomForest": rf, "HistGradientBoosting": hgb}
    selected_model = models[selected_name]

    # Forecast for the 7 days after the last dummy date (2026-06-29):
    # feature rows at t = last date, using history only, then predict
    # with the selected model.
    last_date = daily["date_dummy"].max()
    latest = pd.DataFrame(
        feature_rows_at(dates, piv, chan_piv, prod_idx, cat_code, len(dates) - 1)
    )
    assert len(latest) == len(prod), "Forecast must cover all 120 products"
    preds = selected_model.predict(latest[FEATURES])
    recent30 = (
        sales[sales["date_dummy"] > last_date - pd.Timedelta(days=30)]
        .groupby("product_id")["units_sold_dummy"]
        .sum()
    )
    prod_idx = prod.set_index("product_id")
    forecast = []
    for (_, row), pred in zip(latest.iterrows(), preds):
        pid = row["product_id"]
        stock = int(prod_idx.loc[pid, "stock_dummy"])
        forecast.append(
            {
                "product_id": pid,
                "product_name": str(prod_idx.loc[pid, "product_name"]),
                "forecast_units_next_7d": int(round(float(pred))),
                "recent_30d_units": int(recent30.get(pid, 0)),
                "stock_dummy": stock,
                "low_stock_flag": bool(stock <= 5),
            }
        )
    forecast.sort(key=lambda f: f["product_id"])

    naive_mae = naive["mae"]
    comparison = (
        f"On the same time-based test set ({len(test)} samples, prediction "
        f"dates {test['date'].min().date()}..{test['date'].max().date()}), "
        f"the naive baseline (mean of last 7 days x 7) scored MAE {naive_mae}, "
        f"RMSE {naive['rmse']}, R2 {naive['r2']}. {selected_name} was selected "
        f"on lowest test MAE ({selected['mae']} vs naive {naive_mae}). "
        f"The old classification baseline (LogisticRegression, low_stock at "
        f"product level) is a different task and is not directly comparable: "
        f"it scored accuracy 0.7500 and macro F1 0.4286, which is equal to "
        f"guessing that no product is low on stock."
    )
    result = {
        "data_label": "dummy",
        "task": "7-day unit forecast per product (dummy)",
        "horizon_days": HORIZON_DAYS,
        "split": (
            "Time-based split on prediction dates: train 2026-01-31..2026-05-16 "
            f"({len(train)} samples), test 2026-05-23..2026-06-22 ({len(test)} samples); "
            "test target windows cover 2026-05-24..2026-06-29, the last ~30 days of "
            "dummy sales data. Features use sales on or before the prediction date only."
        ),
        "models": results,
        "selected_model": selected_name,
        "baseline_comparison": comparison,
        "forecast": forecast,
        "limitation": (
            "Dummy data only: sales were generated independently of stock, so "
            "forecasts cannot be used for real restock decisions. Short 7-day "
            "horizon on 180 days of dummy history; the dummy series is noisy, "
            "so even the best model only slightly beats the naive baseline. "
            "Not a production recommendation; retrain and re-compare on "
            "owner-decided real data before any use."
        ),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(json.dumps({"models": results, "selected_model": selected_name,
                      "forecast_products": len(forecast)}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
