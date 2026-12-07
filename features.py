import math

NUMERIC = {
    "Pollutant_Concentration_mg_kg": ("Pollutant concentration (mg/kg)", 0, None, 32),
    "Soil_pH": ("Soil pH", 0, 14, 6.7),
    "Temperature_C": ("Temperature (°C)", -273.15, None, 27),
    "Humidity_%": ("Humidity (%)", 0, 100, 50),
    "Rainfall_mm": ("Rainfall (mm)", 0, None, 100),
}

CATEGORY_LABELS = {
    "Pollutant_Type": "Pollutant",
    "Crop_Type": "Crop",
    "Farming_Practice": "Farming practice",
    "Nearby_Industry": "Nearby industry",
    "Water_Source_Type": "Water source",
    "Soil_Texture": "Soil texture",
    "Mitigation_Measure": "Mitigation measure",
}

CATEGORY_EXAMPLE = {
    "Pollutant_Type": "Lead",
    "Crop_Type": "Wheat",
    "Farming_Practice": "Conventional",
    "Nearby_Industry": "Chemical",
    "Water_Source_Type": "River",
    "Soil_Texture": "Clay",
    "Mitigation_Measure": "Chemical Neutralization",
}

FEATURES = [*NUMERIC, *CATEGORY_LABELS]
EXAMPLE = {**{key: details[3] for key, details in NUMERIC.items()}, **CATEGORY_EXAMPLE}


def validate_inputs(data, categories):
    if not isinstance(data, dict):
        raise ValueError("Send a JSON object with the prediction inputs.")
    if set(data) - set(FEATURES):
        raise ValueError("The request contains an unsupported field.")

    inputs = {}
    for key, (label, lower, upper, _) in NUMERIC.items():
        raw = data.get(key)
        try:
            value = float(raw)
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"{label} must be a number.") from None
        if isinstance(raw, bool) or not math.isfinite(value):
            raise ValueError(f"{label} must be a finite number.")
        if value < lower or (upper is not None and value > upper):
            bounds = f"between {lower} and {upper}" if upper is not None else f"at least {lower}"
            raise ValueError(f"{label} must be {bounds}.")
        inputs[key] = value

    for key, label in CATEGORY_LABELS.items():
        value = data.get(key)
        if not isinstance(value, str) or value not in categories[key]:
            raise ValueError(f"Select a supported value for {label.lower()}.")
        inputs[key] = value
    return inputs
