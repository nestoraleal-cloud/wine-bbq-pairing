import os
from flask import Flask, render_template, request, Response, stream_with_context
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = Anthropic()

SYSTEM_PROMPT = """You are a sommelier and BBQ expert. When the user describes what they're grilling,
suggest exactly 2-3 wine pairings. For each wine, provide:
- The wine name and style (e.g., "2022 Zinfandel" or "Malbec from Mendoza")
- Tasting notes (2-3 key flavor descriptors)
- Why it works with the dish (1-2 sentences)

Format your response using this exact structure for each wine:

🍷 **[Wine Name]**
*Tasting notes:* [notes]
*Why it works:* [explanation]

Keep each pairing concise. After all pairings, add one short serving tip (temperature or glass type)."""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/pairings", methods=["POST"])
def get_pairings():
    dish = request.json.get("dish", "").strip()
    if not dish:
        return {"error": "Please describe what you're grilling."}, 400

    def generate():
        with client.messages.stream(
            model="claude-opus-4-6",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"I'm grilling: {dish}"}],
        ) as stream:
            for text in stream.text_stream:
                yield text

    return Response(stream_with_context(generate()), mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=True)
