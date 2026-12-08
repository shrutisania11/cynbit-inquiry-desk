"""Inquiry classifier for Cynbit's incoming client messages.

Messages from local clients are often a mix of Hindi and English (Hinglish),
with inconsistent spellings ("banwani", "bnwani", "banvani"). Word-level
features break on that, so I use character n-grams instead.
"""
import re
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

DATA_PATH = Path(__file__).parent / "data" / "inquiries.csv"

# below this, the message goes to a person instead of being auto-routed
CONFIDENCE_CUTOFF = 0.40

TEAMS = {
    "website": "Web Development team",
    "seo_marketing": "SEO & Digital Marketing team",
    "mobile_app": "Mobile App team",
    "ai_automation": "AI Automation team",
    "general": "Front desk / HR",
}

URGENT_WORDS = [
    "urgent", "urgently", "asap", "jaldi", "turant", "kal tak", "today",
    "aaj hi", "this week", "crash", "crashing", "down", "not working",
    "nahi ho raha", "band ho gaya",
]

REPLIES = {
    "website": "Hi! Thanks for reaching out to Cynbit. We'd be happy to help with your website. "
               "Could you share a few sites you like and roughly how many pages you need?",
    "seo_marketing": "Hi! Thanks for contacting Cynbit. We can definitely help you show up better on Google. "
                     "Could you share your website link and the area/customers you want to reach?",
    "mobile_app": "Hi! Thanks for reaching out to Cynbit. Happy to discuss your app idea. "
                  "Is it for Android, iOS or both, and do you have designs ready?",
    "ai_automation": "Hi! Thanks for contacting Cynbit. This sounds like a good fit for automation. "
                     "Could you tell us roughly how much time this task takes your team every week?",
    "general": "Hi! Thanks for writing to Cynbit. We've noted your message and the right person "
               "from our team will get back to you shortly.",
}


def clean(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9₹\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def build_model() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=clean, analyzer="char_wb",
                                  ngram_range=(2, 5), sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=2000, C=5, class_weight="balanced")),
    ])


def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def train(df: pd.DataFrame | None = None) -> Pipeline:
    df = load_data() if df is None else df
    model = build_model()
    model.fit(df["text"], df["service"])
    return model


def find_urgency(text: str):
    t = text.lower()
    hits = [w for w in URGENT_WORDS if re.search(r"\b" + re.escape(w) + r"\b", t)]
    return ("High" if hits else "Normal"), hits


def find_budget(text: str):
    """Pulls a rupee amount out of things like '15k', 'rs 20000', '2 lakh', '50 hazaar'."""
    units = {"k": 1e3, "thousand": 1e3, "hazaar": 1e3, "hazar": 1e3, "lakh": 1e5, "lac": 1e5}
    pattern = r"(₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)\s*(k|thousand|hazaar|hazar|lakh|lac)?\b"
    for m in re.finditer(pattern, text.lower()):
        currency, number, unit = m.groups()
        if not currency and not unit:
            continue  # plain numbers like "5 page" are not budgets
        return int(float(number) * units.get(unit, 1))
    return None


def analyze(model: Pipeline, text: str) -> dict:
    probs = model.predict_proba([text])[0]
    ranked = sorted(zip(model.classes_, probs), key=lambda x: -x[1])
    service, confidence = ranked[0]
    urgency, urgency_words = find_urgency(text)
    return {
        "service": service,
        "confidence": float(confidence),
        "top3": [(s, float(p)) for s, p in ranked[:3]],
        "team": TEAMS[service],
        "urgency": urgency,
        "urgency_words": urgency_words,
        "budget": find_budget(text),
        "needs_human": confidence < CONFIDENCE_CUTOFF,
        "reply": REPLIES[service],
    }
