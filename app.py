from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai
import json, re, random

app = Flask(__name__)
CORS(app)

GEMINI_API_KEY = "AIzaSyDkauoapxxPObvjB9852RZJJesteBTNfgI"  # <-- Replace this with your real key

DEFAULT_TOPICS = [
    "Science", "Space", "Animals", "History", "Sports", "Technology",
    "Human Body", "Geography", "Plants", "Inventions", "Earth",
    "Famous Personalities", "World Cultures", "Computer Basics", "Environmental Studies"
]

def get_model():
    global GEMINI_API_KEY
    if not GEMINI_API_KEY:
        raise RuntimeError("API key missing")
    genai.configure(api_key=GEMINI_API_KEY)
    return genai.GenerativeModel("gemini-2.0-flash")  # ✅ Updated stable model

@app.route("/set-api-key", methods=["POST"])
def set_api_key():
    global GEMINI_API_KEY
    key = request.json.get("api_key", "").strip()
    if not key:
        return jsonify({"error": "API key required"}), 400

    try:
        genai.configure(api_key=key)
        test_model = genai.GenerativeModel("gemini-2.0-flash")
        test = test_model.generate_content("Say OK")
        if not test.text:
            return jsonify({"error": "Invalid API key"}), 401
    except:
        return jsonify({"error": "Invalid API key"}), 401

    GEMINI_API_KEY = key
    return jsonify({"success": True, "message": "API key updated successfully!"}), 200

@app.route("/generate-quiz", methods=["POST"])
def generate_quiz():
    data = request.json
    topic = data.get("topic", "").strip()
    num = int(data.get("num_questions", 5))

    if not topic:
        return jsonify({"error": "Topic is required"}), 400

    if topic.lower() == "random":
        topic = random.choice(DEFAULT_TOPICS)

    if num < 1 or num > 20:
        return jsonify({"error": "Number must be 1–20"}), 400

    try:
        model = get_model()
    except:
        return jsonify({"error": "API key expired. Please update it."}), 401

    prompt = f"""
Generate {num} multiple choice questions about {topic}.
Return ONLY pure JSON:
[
  {{
    "question": "",
    "options": ["A","B","C","D"],
    "correct_answer": 0
  }}
]
No markdown, no explanation.
""".strip()

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()
        raw = re.sub(r"```json|```", "", raw).strip()
        questions = json.loads(raw)
        return jsonify({"questions": questions}), 200

    except json.JSONDecodeError:
        return jsonify({"error": "Formatting issue. Try again."}), 500
    except:
        return jsonify({"error": "API key expired. Please update it."}), 401

@app.route("/health")
def health():
    return jsonify({"status": "ok", "model": "gemini-2.0-flash"})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
