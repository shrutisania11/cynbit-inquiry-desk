# Technical Approach: Cynbit Inquiry Desk

## Problem framing
Multi-class text classification (5 classes: website, seo_marketing, mobile_app, ai_automation, general), plus two extraction tasks: urgency and budget.

## Data pipeline
1. **Source (prototype):** 60 messages I wrote to mimic real inquiries, 12 per class, mixing English and Hinglish and covering local business types (shops, hotels, coaching, clinics).
2. **Source (production):** export past inquiries from WhatsApp Business / email / the website contact form, remove names and phone numbers, and have the sales team label them. Even 300–500 real messages should help a lot.
3. **Preprocessing:** lowercase the text, keep only letters, digits and ₹, and collapse spaces.
4. **Features:** TF-IDF on character n-grams (2–5, `char_wb`) with sublinear term frequency.

## Model choice
I compared three setups using 5-fold stratified cross validation:

| Setup | Accuracy |
|---|---|
| Word + char TF-IDF, Logistic Regression | 0.60 |
| Word + char TF-IDF, Linear SVM | 0.62 |
| Char TF-IDF, Logistic Regression | **0.67** |

Character n-grams win because Hinglish has no fixed spelling; word features split the same word into several rare tokens. Logistic Regression gives calibrated-ish probabilities, which the confidence cutoff needs.

**Why not an LLM or a transformer?**
- 60 examples is far too few to fine-tune something like BERT, and multilingual models aren't strong on romanised Hindi.
- An LLM API would send client messages outside the company and add a per-message cost.
- An LLM is a sensible *later* step for drafting replies (see the roadmap), with the classifier still deciding the routing.

## Rules alongside the model
- **Budget:** regex that only accepts a number when it has a currency marker (₹, rs, inr) or a unit (k, lakh, hazaar). This avoids reading "5 page website" as ₹5.
- **Urgency:** a keyword list with word boundaries, so "download" doesn't trigger "down".

## Human in the loop
If the top probability is under 0.40, the message is flagged for manual review. Draft replies are always editable and never sent automatically.

## Evaluation
- `evaluate.py` prints precision/recall per class, the confusion matrix and every wrong prediction.
- Current errors show that SEO vs website is the hardest pair ("website traffic dropped" mentions *website* but is an SEO problem). More real examples of these edge cases are the main fix.
- In production I'd also track: share of messages auto-routed, how often staff re-route them, and time to first reply.

## Execution plan
| Week | Work |
|---|---|
| 1 | Collect and anonymise ~300 past inquiries, and label them with the sales team |
| 2 | Retrain, tune the cutoff on a validation set, and add Hindi (Devanagari) support |
| 3 | Connect to the WhatsApp Business API / contact form webhook, and post results to the team's channel |
| 4 | Shadow mode: the model suggests and people decide; measure agreement |
| 5+ | Go live for high-confidence cases; retrain monthly on corrected labels; try an LLM for reply drafting |

## Limitations
- Small, self-written dataset, so accuracy is indicative only.
- Romanised Hinglish only; Devanagari isn't handled yet.
- One label per message (a client asking for "website + SEO" gets one team).
