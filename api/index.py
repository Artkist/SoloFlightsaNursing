
import os
import json
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate_cards():
    data = request.get_json(silent=True) or {}
    material = (data.get("material") or "").strip()
    count = data.get("count", 10)

    if len(material) < 30:
        return jsonify({
            "error": "Please paste a little more study material (at least 30 characters)."
        }), 400

    if len(material) > 20000:
        return jsonify({
            "error": "Please keep your material under 20,000 characters."
        }), 400

    try:
        count = max(3, min(20, int(count)))
    except (TypeError, ValueError):
        count = 10

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key:
        return jsonify({
            "error": "Gemini API is not configured. Add GEMINI_API_KEY in Vercel."
        }), 503

    prompt = f"""Create {count} nursing-student study flashcards from the material below.
Use only facts supported by the provided material.
Keep questions clear and focused.
Answers should be concise but educational.
Avoid inventing medical advice or unsupported facts.

Return ONLY valid JSON in this exact shape:
[
  {{"question": "Question text", "answer": "Answer text"}}
]

Make a mix of recall and understanding questions where possible.

STUDY MATERIAL:
{material}
"""

    try:
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.3,
                    "responseMimeType": "application/json"
                }
            },
            timeout=60
        )

        response.raise_for_status()
        result = response.json()

        content = result["candidates"][0]["content"]["parts"][0]["text"].strip()
        cards = json.loads(content)

        if not isinstance(cards, list):
            raise ValueError("AI response was not a list")

        clean_cards = []

        for card in cards:
            if isinstance(card, dict) and card.get("question") and card.get("answer"):
                clean_cards.append({
                    "question": str(card["question"]).strip(),
                    "answer": str(card["answer"]).strip()
                })

        if not clean_cards:
            raise ValueError("No usable flashcards were returned")

        return jsonify({"cards": clean_cards[:20]})

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "The AI request took too long. Try shorter study material."
        }), 504

    except requests.exceptions.RequestException as e:
        print("Gemini API connection error:", str(e))

        if e.response is not None:
            print("Gemini status:", e.response.status_code)
            print("Gemini response:", e.response.text[:1000])

        return jsonify({
            "error": "Gemini API request failed. Check Vercel runtime logs."
        }), 502

    except (KeyError, ValueError, json.JSONDecodeError) as e:
        print("AI response parsing error:", str(e))

        return jsonify({
            "error": "The AI returned an unexpected format. Please try again."
        }), 502


if __name__ == "__main__":
    app.run(debug=True)
