import pandas as pd

from features import FEATURES, validate_inputs


def handle_prediction_request(raw_data, artifact):
    inputs = validate_inputs(raw_data, artifact["categories"])
    model = artifact["pipeline"]
    probabilities = model.predict_proba(pd.DataFrame([inputs], columns=FEATURES))[0]
    ranked = sorted(zip(model.classes_, probabilities), key=lambda pair: -pair[1])
    return {
        "prediction": ranked[0][0],
        "scores": [{"label": label, "score": round(float(probability) * 100, 1)}
                   for label, probability in ranked],
        "inputs": inputs,
    }
