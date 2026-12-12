import os
import re
import secrets
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

from flask import Flask, jsonify, render_template, request, session

from support import MAX_MESSAGE, reply

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    MAX_CONTENT_LENGTH=16 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)


@app.get("/")
@app.get("/chat")
def home():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/api/chat")
def chat_api():
    data = request.get_json(silent=True)
    message = data.get("message") if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip() or len(message.strip()) > MAX_MESSAGE:
        return jsonify(error="Enter a message between 1 and 600 characters."), 400
    answer, source, intent = reply(message.strip(), session.get("previous_intent"))
    session["previous_intent"] = intent
    return jsonify(reply=answer, source=source)


@app.post("/api/reset")
def reset_chat():
    session.pop("previous_intent", None)
    return jsonify(status="ok")


@app.post("/whatsapp")
def whatsapp_reply():
    """Experimental Twilio-compatible endpoint; not a production webhook."""
    message = request.form.get("Body", "").strip()
    if not message or len(message) > MAX_MESSAGE:
        answer = "Please send a message between 1 and 600 characters."
    elif re.fullmatch(r"rate\s+[1-5]", message.lower()):
        try:
            with Path(os.getenv("RATINGS_FILE", "ratings.txt")).open("a", encoding="utf-8") as file:
                file.write(message[-1] + "\n")
            answer = "Thank you for your feedback!"
        except OSError:
            answer = "Feedback could not be saved right now."
    elif re.match(r"rate\b", message.lower()):
        answer = "Please rate the chatbot from 1 to 5 (for example: rate 5)."
    else:
        answer, _, _ = reply(message)
    root = Element("Response")
    SubElement(root, "Message").text = answer
    return app.response_class(tostring(root, encoding="utf-8"), mimetype="application/xml")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
