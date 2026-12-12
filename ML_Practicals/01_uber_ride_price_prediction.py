"""Compare Linear Regression and Random Forest for Uber fare prediction."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


CSV_PATH = Path(__file__).with_name("uber.csv")


def main():
    # Load the data and remove incomplete or invalid rides.
    df = pd.read_csv(CSV_PATH)
    required = [
        "fare_amount",
        "pickup_datetime",
        "pickup_longitude",
        "pickup_latitude",
        "dropoff_longitude",
        "dropoff_latitude",
    ]
    df = df.dropna(subset=required).copy()
    df = df[df["fare_amount"] > 0]
    df["pickup_datetime"] = pd.to_datetime(
        df["pickup_datetime"], errors="coerce", utc=True
    )
    df = df.dropna(subset=["pickup_datetime"])

    # Calculate ride distance with the Haversine formula.
    lat1 = np.radians(df["pickup_latitude"])
    lon1 = np.radians(df["pickup_longitude"])
    lat2 = np.radians(df["dropoff_latitude"])
    lon2 = np.radians(df["dropoff_longitude"])
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin((lon2 - lon1) / 2) ** 2
    )
    df["distance_km"] = 6371 * 2 * np.arcsin(np.sqrt(a))
    df["hour"] = df["pickup_datetime"].dt.hour
    df["day"] = df["pickup_datetime"].dt.day_of_week

    if "passenger_count" in df.columns:
        df["passenger_count"] = df["passenger_count"].fillna(1)
    else:
        df["passenger_count"] = 1

    df = df[df["distance_km"].between(0.1, 100)]

    # Plot fare outliers and inspect correlations.
    features = ["distance_km", "hour", "day", "passenger_count"]
    sns.boxplot(x=df["fare_amount"])
    plt.title("Fare Outliers")
    plt.show()

    sns.heatmap(df[features + ["fare_amount"]].corr(), annot=True, cmap="coolwarm")
    plt.title("Feature Correlation")
    plt.show()

    # Remove fare outliers using the IQR rule.
    q1, q3 = df["fare_amount"].quantile([0.25, 0.75])
    iqr = q3 - q1
    df = df[df["fare_amount"].between(q1 - 1.5 * iqr, q3 + 1.5 * iqr)]

    # Limit training size so the random forest runs on a typical laptop.
    df = df.sample(min(len(df), 50_000), random_state=42)
    X = df[features]
    y = df["fare_amount"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=100, random_state=42, n_jobs=-1
        ),
    }

    for name, model in models.items():
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        rmse = np.sqrt(mean_squared_error(y_test, predictions))
        print(f"{name}: R2={r2_score(y_test, predictions):.3f}, RMSE={rmse:.3f}")


if __name__ == "__main__":
    main()
