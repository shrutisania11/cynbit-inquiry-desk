# Cynbit Inquiry Desk

A small ML tool that reads incoming client messages, in English or Hinglish, and:

- routes each one to the right Cynbit team (Web, SEO/Marketing, Mobile App, AI Automation, or General)
- flags urgent messages ("jaldi", "asap", "crashing", ...)
- picks out a budget if one is mentioned ("15k", "rs 20000", "2 lakh")
- drafts a first reply that a person can edit before sending
- sends low-confidence messages to a human instead of guessing

Built for the Cynbit AI/ML Engineer Intern assessment.

## Why this problem

Cynbit is a Jaipur-based agency, and a lot of its leads are likely to be local businesses: shops, hotels, coaching centres, clinics. In my experience, people here rarely write formal emails. They send WhatsApp-style messages like *"meri dukaan ke liye website banwani hai, kitna lagega?"* Off-the-shelf English classifiers handle this kind of text badly, and spellings vary a lot (banwani / bnwani / banvani). Sorting these messages by hand is slow, and a lead that waits a day often goes to a competitor.

## How it works

1. **Cleaning:** lowercase the text and strip punctuation and emojis.
2. **Features:** TF-IDF over **character n-grams (2–5)**. Hinglish spellings vary, but they share chunks of letters, so character features cope better than whole words.
3. **Model:** Logistic Regression with balanced class weights. It is fast, works on small data, and gives probabilities, which I use for the confidence cutoff.
4. **Rules on top:** regex for budget amounts and a keyword list for urgency. These are things rules handle reliably, so there was no need for ML there.
5. **Human fallback:** if the top probability is below 0.40, the message is marked for a person to check.

## Results (5-fold cross validation, 60 hand-written messages)

| Setup | Accuracy |
|---|---|
| Word + char TF-IDF, Logistic Regression | 0.60 |
| Word + char TF-IDF, Linear SVM | 0.62 |
| **Char TF-IDF only, Logistic Regression (used)** | **0.67** |

These numbers are honest but modest. The dataset is tiny and I wrote it myself, so the main next step is collecting real (anonymised) inquiries. Run `python evaluate.py` to see the full report and every misclassified example.

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q          # tests
python evaluate.py           # accuracy report
python -m streamlit run app.py
```

## Files

- `model.py`: training, prediction, and budget/urgency extraction
- `app.py`: Streamlit app with single-message and bulk CSV modes
- `evaluate.py`: cross-validation report
- `data/inquiries.csv`: training messages
- `reports/`: opportunity report and technical approach
- `tests/`: unit tests
