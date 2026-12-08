import json
from google import genai
from PIL import Image

# Gemini Client
client = genai.Client(
    api_key="YOUR_API_KEY"
)

PROMPT = """
Look at this person's face.

Your task is NOT to identify the person.

Only classify them into one of these categories:

- Student (approximately 5–20 years old)
- Adult (21+ years old)

Return ONLY valid JSON.

{
    "category": "Student" or "Adult",
    "estimated_age": 0,
    "confidence": 0
}
"""


def analyze_frame(image_path: str):
    image = Image.open(image_path)
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=[PROMPT, image]
    )

    try:
        data = json.loads(response.text)
        data["status"] = (
            "block"
            if data["category"].lower() == "student"
            else "unblock"
        )

        with open("status.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

        print("Saved to status.json")
        print(json.dumps(data, indent=4))
        return data

    except Exception as e:
        print("Failed to parse Gemini response.")
        print(response.text)
        print(e)
        return None