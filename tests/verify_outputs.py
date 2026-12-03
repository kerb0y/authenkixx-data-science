"""Verification checks for Data Science outputs (dummy data only).

Run: python tests/verify_outputs.py
Checks the JSON outputs against the dummy CSVs without retraining:
- baseline_model.json has the reproduced metrics and row counts.
- forecast_model.json follows the shared contract schema, covers all
  120 dummy products, has no negative forecasts, and its low-stock
  flags match stock_dummy <= 5 in the products file.
- business_summary.json totals match the dummy sales file.
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(BASE, "outputs", name), encoding="utf-8") as f:
        return json.load(f)


def main():
    errors = []

    def check(cond, msg):
        print(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            errors.append(msg)

    import pandas as pd

    prod = pd.read_csv(os.path.join(BASE, "data", "nike_dummy", "nike_products_dummy.csv"))
    sales = pd.read_csv(os.path.join(BASE, "data", "nike_dummy", "nike_sales_dummy.csv"))

    base = load("baseline_model.json")
    check(base["data_label"] == "dummy", "baseline data_label is dummy")
    check(base["accuracy"] == 0.8333, f"baseline accuracy is 0.8333 (got {base['accuracy']})")
    check(base["macro_f1"] == 0.4545, f"baseline macro F1 is 0.4545 (got {base['macro_f1']})")
    check(base["train_rows"] == 96 and base["test_rows"] == 24, "baseline train/test rows 96/24")

    fc = load("forecast_model.json")
    check(fc["data_label"] == "dummy", "forecast data_label is dummy")
    check(fc["horizon_days"] == 7, "forecast horizon is 7 days")
    check(fc["task"] == "7-day unit forecast per product (dummy)", "forecast task string matches contract")
    check(len(fc["models"]) >= 4, f"at least 4 models compared (got {len(fc['models'])})")
    names = [m["name"] for m in fc["models"]]
    check(any(n.startswith("Naive") for n in names), "naive baseline present in comparison")
    for m in fc["models"]:
        check(all(k in m for k in ("name", "mae", "rmse", "r2", "notes")), f"model {m['name']} has mae/rmse/r2/notes")
    check(fc["selected_model"] in names, f"selected model {fc['selected_model']} is one of the compared models")
    check(len(fc["forecast"]) == 120, f"forecast covers 120 products (got {len(fc['forecast'])})")
    ids = {f["product_id"] for f in fc["forecast"]}
    check(ids == set(prod["product_id"]), "forecast product ids match the products file")
    check(all(f["forecast_units_next_7d"] >= 0 for f in fc["forecast"]), "no negative forecast units")
    stock = dict(zip(prod["product_id"], prod["stock_dummy"]))
    check(
        all(f["low_stock_flag"] == (stock[f["product_id"]] <= 5) for f in fc["forecast"]),
        "low_stock_flag matches stock_dummy <= 5",
    )
    check(bool(fc["limitation"]), "forecast limitation text present")

    summary = load("business_summary.json")
    check(summary["rows"] == len(sales), "business summary rows match sales file")
    check(
        summary["total_units_sold_dummy"] == int(sales["units_sold_dummy"].sum()),
        "business summary total units match sales file",
    )

    print(f"\n{len(errors)} failure(s)" if errors else "\nAll checks passed.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
