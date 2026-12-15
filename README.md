# ThreatX AI

Evidence-based fraud checker for Bangladesh (English · বাংলা · Banglish). Next.js 15 + TypeScript + Tailwind v4 + MongoDB.

```
npm install
cp .env.example .env.local   # fill OPENAI_API_KEY, MONGODB_URI, ADMIN_* (WEB_RISK_API_KEY optional)
npm run dev                  # http://localhost:3000
```

## How detection works
Rules + **trained ML classifier** (TF-IDF + logistic regression, pure TypeScript at runtime) + URL heuristics + optional Google Web Risk + contextual LLM → **ML-led evidence fusion** → risk category with evidence, source and limitations. The LLM never decides alone; when models disagree the result is capped and flagged.

## Learning loop (privacy-first)
Reports → PII masking → dedupe + campaign key → moderator approves + labels → *verified candidates only* → `python ml/retrain.py` (manual, gated on F1 and false-alarm rate, versioned). Raw reports never train the model.

## ML / research workflow
```
node ml/export_rules.cjs && python ml/build_dataset.py && python ml/train_eval.py
python ml/hybrid_eval.py && node ml/parity.cjs && node ml/unit_privacy.cjs
```
Docs: `docs/01…06*.md`, research corpus in `docs/research/`.

## Honest status
- Training/test data is an **author-written synthetic seed** (1,529 rows); reported metrics are prototype benchmarks, **not real-world accuracy**.
- Research corpus: 50 real records (Crossref/arXiv), abstract-level extraction only; only 12 mention Bangladesh/Bangla.
- Not done: transformer fine-tuning (BanglaBERT/XLM-R), real Bangla/Banglish SMS data, Google Web Risk (key not configured), temporal test set.

## Community number reports
People can report a phone number with a category and a reason (Community → Report → Phone). Stored in MongoDB `number_reports` (number as a one-way hash, masked display form, PII-masked reason).
- **Anti-prank rule:** a number appears in other people's checks only after **3 independent reporters** (`PHONE_ALERT_THRESHOLD`, default 3). The same network or the same device can report a given number once, and at most 10 numbers per day.
- When the threshold is met, scanning any text/screenshot containing that number shows a "Community reports" card and raises the result to at least "verify" (5+ reports: "suspicious"). It is always worded as an unverified community signal, never as proof.
- Limit: reporter identity is a salted hash of IP + a browser-stored id, not an account, so a determined person with many devices/networks could still inflate counts. Moderators can mark a report `rejected` in the database to remove it from counts.
