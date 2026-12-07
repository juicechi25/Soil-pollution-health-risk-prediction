import json
from functools import cache
from pathlib import Path

import joblib
from flask import Flask, jsonify, render_template, request

from features import CATEGORY_LABELS, EXAMPLE, NUMERIC
from nsw_status import STATUS_EXPLANATIONS, STATUS_GUIDE
from predict import handle_prediction_request
from train import MODEL

NSW_SITES = Path(__file__).resolve().parent / "data/nsw_notified_sites.json"


@cache
def load_model(path):
    return joblib.load(path)


@cache
def load_nsw_sites(path):
    snapshot = json.loads(path.read_text(encoding="utf-8"))
    suburbs = {}
    for site in snapshot["sites"]:
        suburb = site["Suburb"]
        if suburb:
            suburbs.setdefault(suburb.casefold(), []).append(site)
    return snapshot, suburbs


def create_app(model_path=MODEL, nsw_path=NSW_SITES):
    app = Flask(__name__)

    @app.errorhandler(FileNotFoundError)
    def missing_model(error):
        message = "The demo model is missing. Run python train.py first."
        if request.path == "/predict":
            return jsonify(error=message), 503
        return message, 503

    @app.get("/")
    def home():
        return render_template("index.html", active="home")

    @app.get("/everyday")
    def everyday():
        snapshot, suburbs = load_nsw_sites(nsw_path)
        suburb = request.args.get("suburb", "").strip()
        matches = suburbs.get(suburb.casefold(), [])
        return render_template(
            "everyday.html", active="everyday",
            suggestions=[sites[0]["Suburb"] for sites in suburbs.values()],
            suburb=suburb, matches=matches, snapshot=snapshot,
            status_explanations=STATUS_EXPLANATIONS, status_guide=STATUS_GUIDE,
        )

    @app.get("/industry")
    def industry():
        artifact = load_model(model_path)
        return render_template(
            "industry.html", active="industry", numbers=NUMERIC, labels=CATEGORY_LABELS,
            categories=artifact["categories"], example=EXAMPLE,
        )

    @app.post("/predict")
    def predict():
        try:
            data = request.get_json(silent=True)
            return jsonify(handle_prediction_request(data, load_model(model_path)))
        except ValueError as error:
            return jsonify(error=str(error)), 400

    return app


app = create_app()

if __name__ == "__main__":
    app.run(port=5001)
