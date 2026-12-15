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
        return jsonify({"error": "Please paste a little more study material (at least 30 characters)."}), 400
    if len(material) > 20000:
        return jsonify({"error": "Please keep your material under 20,000 characters."}), 400

    try:
        count = max(3, min(20, int(count)))
    except (TypeError, ValueError):
        count = 10

    api_key = os.getenv("AI_GATEWAY_API_KEY")
    model = os.getenv("AI_GATEWAY_MODEL")

    if not api_key or not model:
        return jsonify({
            "error": "AI is not configured yet. Add AI_GATEWAY_API_KEY and AI_GATEWAY_MODEL in your Vercel project environment variables."
        }), 503

    prompt = f"""Create {count} nursing-student study flashcards from the material below.
Use only facts supported by the provided material. Keep questions clear and focused.
Answers should be concise but educational. Avoid inventing medical advice or unsupported facts.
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
            "https://ai-gateway.vercel.sh/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": "You create accurate, source-grounded nursing study flashcards. Return strict JSON only."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.3
            },
            timeout=60
        )
        response.raise_for_status()
        result = response.json()
        content = result["choices"][0]["message"]["content"].strip()

        if content.startswith("```"):
            content = content.strip("`")
            if content.lower().startswith("json"):
                content = content[4:].strip()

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
            "error": "The AI request took too long. Try again with shorter study material."
        }), 504

    except requests.exceptions.RequestException as e:
        print("AI Gateway connection error:", str(e))

        if e.response is not None:
            print("Gateway status:", e.response.status_code)
            print("Gateway response:", e.response.text[:1000])

        return jsonify({
            "error": "AI Gateway request failed. Check the Vercel runtime logs."
        }), 502

    except (KeyError, ValueError, json.JSONDecodeError) as e:
        print("AI response parsing error:", str(e))
        return jsonify({
            "error": "The AI returned an unexpected format. Please try again."
        }), 502


if __name__ == "__main__":
    app.run(debug=True)
