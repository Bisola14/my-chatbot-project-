"""Shared reply logic for the web and WhatsApp interfaces."""
import os
import re
import subprocess

FAQS = {
    "delivery": "Standard demo delivery takes 3–5 business days.",
    "shipping": "Demo shipping costs depend on location; orders over €50 qualify for free shipping.",
    "returns": "The demo return policy allows unused items in original packaging within 14 days.",
    "refund": "Demo refunds are processed within 5–7 business days after inspection.",
    "products": "Our sample catalogue includes skincare, haircare, makeup and beauty accessories.",
    "services": "Sample services include facials, hair styling, manicures and makeup.",
    "appointment": "For this demo, appointments should be requested at least 48 hours ahead.",
    "cancellation": "The sample policy asks for cancellations at least 24 hours in advance.",
    "pricing": "Prices vary by treatment. This demo does not have a live price list.",
    "promotions": "This demo illustrates promotions and loyalty points; no active offers are connected.",
    "order": "This demo illustrates ordering and tracking. No real orders are processed.",
    "contact": "Human support is not connected in this demo. Please use the actual business's official contact channel.",
    "about": "AF Beauty Castle is the example beauty business used in this customer-support prototype.",
    "privacy": "Please do not share payment details or sensitive personal information in this prototype.",
}
ALIASES = {
    "contact": ("human", "live agent", "contact", "support team", "feedback", "phone number", "email"),
    "privacy": ("privacy", "payment information", "personal information", "credit card"),
    "refund": ("refund",),
    "returns": ("return", "returns"),
    "cancellation": ("cancel", "cancellation", "reschedule"),
    "shipping": ("shipping", "shipping charges"),
    "delivery": ("delivery", "deliver", "arrive"),
    "appointment": ("appointment", "book"),
    "pricing": ("price", "pricing", "cost", "how much"),
    "promotions": ("discount", "discounts", "promotion", "promotions", "loyalty"),
    "order": ("order", "tracking", "track"),
    "products": ("products", "product", "skincare", "haircare"),
    "services": ("services", "facial", "facials"),
    "about": ("af beauty castle",),
}
FALLBACK = "I couldn't answer that right now. Try asking about delivery, returns, products or appointments, or type 'talk to a human'."
MAX_MESSAGE = 600


def normalize(text):
    return " ".join(re.findall(r"\w+", text.lower()))


def find_intent(text, previous_intent=None):
    normalized = normalize(text)
    if normalized in {"tell me more", "more details", "can you tell me more"}:
        return previous_intent if previous_intent in FAQS else None
    for intent, phrases in ALIASES.items():
        if any(re.search(r"\b" + re.escape(p) + r"\b", normalized) for p in phrases):
            return intent
    return None


def ollama_reply(message):
    context = "\n".join(FAQS.values())
    prompt = (
        "You are a concise customer-support assistant for a fictional beauty business. "
        "Use only the following sample information. Do not invent prices, policies or contact details. "
        "If information is missing, say so. Do not request personal data.\n"
        + context + "\nCustomer question: " + message
    )
    try:
        result = subprocess.run(
            ["ollama", "run", os.getenv("OLLAMA_MODEL", "qwen2.5")],
            input=prompt, capture_output=True, text=True, timeout=20, check=True
        )
        return result.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def reply(message, previous_intent=None):
    """Return (answer, source, intent); deterministic FAQs do not require Ollama."""
    intent = find_intent(message, previous_intent)
    if intent:
        return FAQS[intent], "FAQ", intent
    if normalize(message) in {"hi", "hello", "hey"}:
        return "Hello! Ask me about delivery, returns, products or appointments.", "FAQ", None
    if os.getenv("ENABLE_OLLAMA", "0") == "1":
        answer = ollama_reply(message)
        if answer:
            return answer, "AI", None
    return FALLBACK, "Fallback", None
