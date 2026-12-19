
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor


MODEL_PATH = Path("models/expense_prediction.pkl")


def predict_next_month_expense(transactions):

    df = pd.DataFrame(transactions)

    if df.empty:
        return None

    df = df[df["transaction_type"] == "Expense"].copy()

    if df.empty:
        return None

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["transaction_date", "amount"]
    )

    if df.empty:
        return None

    monthly = (
        df.set_index("transaction_date")["amount"]
        .resample("MS")
        .sum()
    )

    if len(monthly) < 6:
        return None

    values = monthly.to_numpy(dtype=float)

    X = []
    y = []

    for i in range(3, len(values)):
        X.append([
            i,
            values[i - 1],
            np.mean(values[i - 3:i])
        ])
        y.append(values[i])

    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    model.fit(X, y)

    next_features = [[
        len(values),
        values[-1],
        np.mean(values[-3:])
    ]]

    prediction = model.predict(next_features)[0]

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(model, MODEL_PATH)

    return max(0, float(prediction))
    