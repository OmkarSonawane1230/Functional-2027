"""Classify diabetes outcomes with K-Nearest Neighbors."""

from pathlib import Path

import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


CSV_PATH = Path(__file__).with_name("diabetes.csv")


def main():
    # Load the data and separate features from the target.
    df = pd.read_csv(CSV_PATH)
    target = "Outcome" if "Outcome" in df.columns else df.columns[-1]
    X = df.drop(columns=[target]).apply(pd.to_numeric, errors="coerce")
    y = pd.to_numeric(df[target], errors="coerce")
    valid_rows = y.notna()
    X = X.loc[valid_rows].copy()
    y = y.loc[valid_rows].astype(int)

    # Zero is not a valid measurement for these columns, so treat it as missing.
    for column in ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]:
        if column in X.columns:
            X[column] = X[column].replace(0, float("nan"))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Impute missing values and scale because KNN uses distances.
    model = make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        KNeighborsClassifier(n_neighbors=5),
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    # Print the requested classification measures.
    accuracy = accuracy_score(y_test, predictions)
    print("Confusion matrix:\n", confusion_matrix(y_test, predictions))
    print(f"Accuracy: {accuracy:.3f}")
    print(f"Error rate: {1 - accuracy:.3f}")
    print(f"Precision: {precision_score(y_test, predictions, zero_division=0):.3f}")
    print(f"Recall: {recall_score(y_test, predictions, zero_division=0):.3f}")


if __name__ == "__main__":
    main()
