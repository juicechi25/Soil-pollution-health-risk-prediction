import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from features import CATEGORY_LABELS, FEATURES, NUMERIC

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "soil_training.csv.gz"
MODEL = ROOT / "artifacts" / "soil_pipeline.joblib"
TARGET = "Disease_Type"
GROUP = "Region"
SEED = 42


def pipeline(estimator):
    preprocessing = ColumnTransformer([
        ("numbers", StandardScaler(), list(NUMERIC)),
        ("categories", OneHotEncoder(handle_unknown="ignore", sparse_output=False), list(CATEGORY_LABELS)),
    ])
    return make_pipeline(preprocessing, estimator)


def train(data_path, model_path):
    data = pd.read_csv(data_path)
    data["Nearby_Industry"] = data["Nearby_Industry"].fillna("Not recorded")
    X, y, groups = data[FEATURES], data[TARGET], data[GROUP]
    train_indices, test_indices = next(
        GroupShuffleSplit(n_splits=1, test_size=2, random_state=SEED).split(X, y, groups)
    )
    X_train, X_test = X.iloc[train_indices], X.iloc[test_indices]
    y_train, y_test = y.iloc[train_indices], y.iloc[test_indices]
    train_groups = groups.iloc[train_indices]
    folds = list(StratifiedGroupKFold(n_splits=3).split(X_train, y_train, train_groups))
    labels = sorted(y.unique())
    report = {
        "train_rows": len(X_train),
        "test_rows": len(X_test),
        "train_regions": sorted(train_groups.unique()),
        "test_regions": sorted(groups.iloc[test_indices].unique()),
        "labels": labels,
        "models": {},
    }
    knn = pipeline(KNeighborsClassifier(n_neighbors=5, weights="distance", p=1))
    candidates = {
        "majority_baseline": pipeline(DummyClassifier(strategy="most_frequent")),
        "knn": knn,
        "stack": StackingClassifier(
            estimators=[
                ("knn", pipeline(KNeighborsClassifier(n_neighbors=5, weights="distance", p=1))),
                ("forest", pipeline(RandomForestClassifier(
                    n_estimators=60, max_depth=16, min_samples_leaf=3, random_state=SEED,
                ))),
            ],
            final_estimator=LogisticRegression(max_iter=1000),
            cv=folds,
        ),
    }
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        report["models"][name] = {
            "accuracy": accuracy_score(y_test, predictions),
            "macro_f1": f1_score(y_test, predictions, labels=labels, average="macro", zero_division=0),
            "per_class": classification_report(
                y_test, predictions, labels=labels, output_dict=True, zero_division=0,
            ),
            "confusion_matrix": confusion_matrix(y_test, predictions, labels=labels).tolist(),
        }

    # Use the prespecified lightweight model. Holdout scores are for evaluation.
    categories = {key: sorted(X_train[key].unique()) for key in CATEGORY_LABELS}
    model_path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=model_path.parent, delete=False) as output:
        temporary_path = Path(output.name)
    try:
        joblib.dump({"pipeline": knn, "categories": categories}, temporary_path, compress=3)
        os.replace(temporary_path, model_path)
    finally:
        temporary_path.unlink(missing_ok=True)
    report["served_model"] = "knn"
    model_path.with_suffix(".metrics.json").write_text(json.dumps(report, indent=2) + "\n")
    for name, scores in report["models"].items():
        print(f"{name}: accuracy={scores['accuracy']:.3f}, macro F1={scores['macro_f1']:.3f}")
    print(f"Saved {model_path} and {model_path.with_suffix('.metrics.json')}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate and export the soil demo model.")
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--output", type=Path, default=MODEL)
    args = parser.parse_args()
    train(args.data, args.output)
