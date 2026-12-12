# ML Practicals: Quick Guide

## Common program pattern

1. Load the CSV and clean missing or invalid values.
2. Separate input features (`X`) from the target (`y`) when predicting a label or value.
3. Split data into training and test sets; scale features when the algorithm uses distances or gradients.
4. Train the model with `fit`, make test predictions with `predict`, then print evaluation scores.
5. Plot only where it helps explain the data or model.

Clustering and gradient descent do not use a target column or train/test split.

## Running the files

Keep each CSV beside its matching `.py` file, or change the `CSV_PATH` value near the top of the file. Install `pandas`, `numpy`, `matplotlib`, `seaborn`, and `scikit-learn`, then run a practical from a terminal:

```bash
python 01_uber_ride_price_prediction.py
```
