"""Cluster numeric sales data with K-Means and visualize the results."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler


CSV_PATH = Path(__file__).with_name("sales_data_sample.csv")


def main():
    # Keep numeric features and remove obvious order identifiers.
    df = pd.read_csv(CSV_PATH, encoding="latin1")
    identifier_columns = [
        column
        for column in ["ORDERNUMBER", "ORDERLINENUMBER"]
        if column in df.columns
    ]
    numeric = df.select_dtypes(include="number").drop(
        columns=identifier_columns
    )
    numeric = numeric.dropna(axis=1, how="all")
    numeric = numeric.fillna(numeric.median())

    if numeric.shape[1] < 2:
        raise ValueError("The dataset needs at least two numeric features.")
    if len(numeric) < 2:
        raise ValueError("The dataset needs at least two rows.")

    X_scaled = StandardScaler().fit_transform(numeric)
    print("Features used:", list(numeric.columns))

    # Plot inertia for different k values to help select the cluster count.
    max_k = min(10, len(numeric) - 1)
    inertias = []
    for k in range(1, max_k + 1):
        model = KMeans(n_clusters=k, random_state=42, n_init=10)
        model.fit(X_scaled)
        inertias.append(model.inertia_)

    plt.plot(range(1, max_k + 1), inertias, marker="o")
    plt.xlabel("Number of clusters (k)")
    plt.ylabel("Inertia")
    plt.title("Elbow Method")
    plt.grid(True)
    plt.show()

    # Choose k after inspecting the elbow plot.
    k = 3
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(X_scaled)
    print("Rows in each cluster:\n", pd.Series(labels).value_counts().sort_index())

    # Reduce the data to two dimensions for a simple cluster plot.
    points = PCA(n_components=2).fit_transform(X_scaled)
    plt.scatter(points[:, 0], points[:, 1], c=labels, cmap="viridis", s=20)
    plt.xlabel("Principal component 1")
    plt.ylabel("Principal component 2")
    plt.title("Sales Data Clusters")
    plt.show()


if __name__ == "__main__":
    main()
