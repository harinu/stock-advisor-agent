from flask import Flask, request, jsonify
from transformers import pipeline
from functools import wraps
from flask import request, Response

app = Flask(__name__)

# Simple token-based authentication
API_TOKEN = "your_secure_token_here"

def require_api_token(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if token != f"Bearer {API_TOKEN}":
            return Response('Unauthorized', 401)
        return f(*args, **kwargs)
    return decorated

# Initialize the generative AI model pipeline (GPT-J or similar)
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
generator = pipeline("text-generation", model="EleutherAI/gpt-j-6B")

@app.route("/summarize", methods=["POST"])
@require_api_token
def summarize():
    data = request.json
    text = data.get("text", "")
    if not text:
        return jsonify({"error": "No text provided"}), 400
    summary = summarizer(text, max_length=150, min_length=40, do_sample=False)
    return jsonify({"summary": summary[0]['summary_text']})

@app.route("/recommend", methods=["POST"])
@require_api_token
def recommend():
    data = request.json
    market_summary = data.get("market_summary", "")
    news_summary = data.get("news_summary", "")
    if not market_summary or not news_summary:
        return jsonify({"error": "Missing input data"}), 400
    prompt = (
        f"Based on the following market data summary and financial news summary, "
        f"generate a clear buy or sell recommendation for stocks or ETFs, "
        f"including reasoning and suggested action:\n\n"
        f"Market Data Summary:\n{market_summary}\n\n"
        f"News Summary:\n{news_summary}\n\n"
        f"Recommendation:"
    )
    generated = generator(prompt, max_length=200, num_return_sequences=1)
    recommendation = generated[0]['generated_text'][len(prompt):].strip()
    return jsonify({"recommendation": recommendation})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)