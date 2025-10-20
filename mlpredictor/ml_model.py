# mlpredictor/ml_model.py
from pathlib import Path
import joblib
import pandas as pd

# Resolve model file reliably
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = (
    BASE_DIR / "irrigation_model0.pkl"
)  # put your model here: mlpredictor/rf_model.pkl

try:
    ml_model = joblib.load(MODEL_PATH)
except Exception as e:
    print(f"[ml_model] Error loading model: {e}")
    ml_model = None


def predict_irrigation(soil_moisture: float, water_level: float):
    """
    Returns 1 (irrigation needed) or 0 (not needed); None if model not loaded.
    """
    if ml_model is None:
        return None

    df = pd.DataFrame([{"soil_moisture": soil_moisture, "water_level": water_level}])
    pred = ml_model.predict(df)
    return int(pred[0])
