"""Compare KNN and SVM for binary email spam classification."""

from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


CSV_PATH = Path(__file__).with_name("emails.csv")


def main():
    # Load the data and find a commonly named target column.
    df = pd.read_csv(CSV_PATH)
    target_names = {"prediction", "label", "spam", "class"}
    target = next(
        (column for column in df.columns if column.lower() in target_names),
        df.columns[-1],
    )
    y = df[target]

    # Convert text labels or numeric labels to 0 (Normal) and 1 (Spam).
    if y.dtype == "object":
        labels = y.str.strip().str.lower().map(
            {
                "normal": 0,
                "not spam": 0,
                "ham": 0,
                "abnormal": 1,
                "spam": 1,
            }
        )
        y = labels.fillna(pd.to_numeric(y, errors="coerce"))
    y = pd.to_numeric(y, errors="coerce")

    valid_rows = y.notna()
    # This dataset uses 0 for Normal and positive values for Spam.
    y = (y.loc[valid_rows] > 0).astype(int)
    X = df.loc[valid_rows].drop(columns=[target])
    id_columns = [
        column
        for column in X.columns
        if column.lower() in {"email no.", "email_no", "email"}
    ]
    X = X.drop(columns=id_columns)
    X = X.select_dtypes(include="number").fillna(0)

    print(f"Target column: {target}")
    print("Labels: 0 = Normal, 1 = Spam")

    # Split the data and scale features as part of each model pipeline.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    models = {
        "KNN": make_pipeline(
            StandardScaler(), KNeighborsClassifier(n_neighbors=5)
        ),
        "SVM": make_pipeline(StandardScaler(), SVC(kernel="rbf")),
    }

    # Compare accuracy, confusion matrix, and classification report.
    for name, model in models.items():
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        print(f"\n{name} accuracy: {accuracy_score(y_test, predictions):.3f}")
        print("Confusion matrix:\n", confusion_matrix(y_test, predictions))
        print(
            classification_report(
                y_test,
                predictions,
                target_names=["Normal", "Spam"],
                zero_division=0,
            )
        )


if __name__ == "__main__":
    main()
