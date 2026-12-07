# Is That Good Dirt?

A Flask demo that uses soil measurements and site conditions to classify scenarios into disease labels from a synthetic and interpolated dataset. The ranked scores describe the classifier’s output. They do not estimate a person's chance of developing disease or establish whether soil is safe.

## Run locally

Use Python 3.13. The current training and app workflow uses the bundled data and does not require Git LFS model downloads. To skip the legacy model download when cloning with Git LFS installed, set `GIT_LFS_SKIP_SMUDGE=1` for the clone.

```sh
git clone https://github.com/juicechi25/Soil-pollution-health-risk-prediction.git
cd Soil-pollution-health-risk-prediction
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python train.py
python app.py
```

On Windows, activate the environment with `.venv\Scripts\activate` from Command Prompt or use the environment’s Python executable directly.

Open **http://127.0.0.1:5001** to choose a portal.

- **Industry portal** (`/industry`) accepts site measurements and nearby industry. Select **Run prediction** to try the prefilled example.
- **Everyday portal** (`/everyday`) looks up notified sites by NSW suburb using the bundled NSW EPA snapshot. Search by suburb name, for example Parramatta. The results describe EPA listings, and a suburb with no matches may still contain contaminated land. Refresh the snapshot with `python update_nsw_sites.py`. The site records are separate from the industry demo’s training data.

For the industry portal, the result shows the model scores and the inputs used. All measurements and categories in the request are validated server-side. The API accepts the same fields shown in the form and returns `prediction`, ranked `scores`, and validated `inputs`.

After training, run the smoke tests in another terminal with the environment active.

```sh
python -m unittest discover -s tests -v
```

## Training and evaluation

`python train.py` compares a majority-class baseline, a distance-weighted KNN, and a stack of KNN and random forest. Transformations are fit within each model’s training split, including inside the stack’s cross-validation folds. The script exports the prespecified KNN with its preprocessing and supported categories to `artifacts/soil_pipeline.joblib`. The app loads that same artifact. The generated `artifacts/soil_pipeline.metrics.json` reports the regions, class order, per-class metrics, and confusion matrices, with true labels on rows and predictions on columns.

The fixed region holdout trains on 14,930 rows from Australia, Europe, North America, and South America. It evaluates on 15,215 rows from Africa and Asia. Region is used for splitting only.

| Model | Accuracy | Macro F1 |
| --- | ---: | ---: |
| Majority-class baseline | 19.4% | 0.065 |
| Distance-weighted KNN (served) | 40.0% | 0.400 |
| Stack | 40.8% | 0.408 |

## Data and limitations

`data/soil_training.csv.gz` contains 30,145 rows projected from the original project file `soil_pollution_diseases_interpolated_synthetic_corrected.csv`. It contains only the form features, the disease label, and the source region. Missing nearby industry values are represented as **Not recorded**. The original file provides no row-level flags for synthetic or interpolated records and no parent-record identifiers. Region grouping limits overlap across the split, but cannot establish independence among generated records. The project has no external validation on measured soil exposures linked to observed health outcomes.

## Author

**Tingyu (Judy) Chi**
