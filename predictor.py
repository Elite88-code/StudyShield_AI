import os
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "model", "classifier.pkl")
VEC_PATH = os.path.join(BASE_DIR, "model", "vectorizer.pkl")

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VEC_PATH)


def predict(title):

    X = vectorizer.transform([title])

    prediction = model.predict(X)[0]

    confidence = float(model.predict_proba(X).max())

    return prediction, confidence