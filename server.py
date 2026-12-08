import json

from flask import Flask, request, jsonify
from flask_cors import CORS

from predictor import predict

app = Flask(__name__)

CORS(app)


@app.route("/predict", methods=["POST"])
def classify():

    data = request.json

    title = data.get("title", "").strip()

    if title == "":

        return jsonify({

            "success": False,

            "message": "Title Missing"

        })

    prediction, confidence = predict(title)

    return jsonify({

        "success": True,

        "prediction": prediction,

        "confidence": round(confidence * 100, 2)

    })


@app.route("/status")
def status():
    try:
        with open("status.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return jsonify(data)
    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


@app.route("/")
def home():

    return "AI Study Blocker Backend Running"


if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False
    )