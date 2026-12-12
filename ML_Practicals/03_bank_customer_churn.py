"""Train a neural network classifier to predict bank customer churn."""

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


CSV_PATH = Path(__file__).with_name("Churn_Modelling.csv")


def main():
    # Load the data, remove identifiers, and separate the target.
    df = pd.read_csv(CSV_PATH).dropna(subset=["Exited"])
    identifier_columns = [
        column for column in ["RowNumber", "CustomerId", "Surname"] if column in df
    ]
    X = df.drop(columns=identifier_columns + ["Exited"])
    y = df["Exited"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Scale numeric columns and one-hot encode categorical columns.
    numeric_columns = X.select_dtypes(include="number").columns
    categorical_columns = X.select_dtypes(exclude="number").columns
    preprocess = ColumnTransformer(
        [
            ("numbers", StandardScaler(), numeric_columns),
            (
                "categories",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_columns,
            ),
        ]
    )

    # Regularization, tuned layers, and early stopping help limit overfitting.
    model = Pipeline(
        [
            ("preprocess", preprocess),
            (
                "network",
                MLPClassifier(
                    hidden_layer_sizes=(32, 16),
                    activation="relu",
                    alpha=0.001,
                    early_stopping=True,
                    max_iter=300,
                    random_state=42,
                ),
            ),
        ]
    )
    model.fit(X_train, y_train)

    # Evaluate churn predictions.
    predictions = model.predict(X_test)
    print(f"Accuracy: {accuracy_score(y_test, predictions):.3f}")
    print("Confusion matrix:\n", confusion_matrix(y_test, predictions))
    print(
        classification_report(
            y_test,
            predictions,
            target_names=["Stayed", "Churned"],
            zero_division=0,
        )
    )


if __name__ == "__main__":
    main()
