# Master dataset — documentation (Phase 2–4)

File: `ml/data/master_dataset.csv` (built by `ml/build_dataset.py`, 1,529 rows).
Schema: sample_id, message_text, language, fraud_status, fraud_category, source, source_reference, verification_status, campaign_id, collection_date, privacy_status, split.

## ⚠️ What this dataset is — and is not
- **Author-written synthetic seed data** (template + slot filling) modelled on publicly described Bangladesh scam patterns (MFS/bKash/Nagad OTP theft, phishing links, fake jobs, prizes, impersonation, investment, e-commerce/parcel fees) and on legitimate MFS/bank/telecom notices.
- It is **not** scraped or collected from real victims; it contains **no real personal data** (`privacy_status = no_real_pii`).
- Therefore every metric measured on it is a *prototype benchmark*, **not real-world accuracy**.

## Composition
| | bn | en | banglish | total |
|---|---|---|---|---|
| rows | 499 | 515 | 515 | 1,529 |
Fraud 949 / legitimate 580. Fraud categories: otp_pin_harvesting, phishing, financial_scam, impersonation, job_scam, investment_scam, ecommerce_scam. Legitimate: legitimate_txn, legitimate_awareness (hard negatives: genuine "never share OTP" notices, OTP delivery SMS, fraud-warning news), legitimate_general, legitimate_service.

## Leakage control
`campaign_id = category-language-templateIndex`. Splits are made **by campaign** — a whole template (all its slot variants) lives in exactly one of train / val / test. The test set therefore measures **unseen scam wording**, not memorisation. Exact duplicates removed; masked PII not needed (synthetic).

## Known limitations
1. Templates are few (4 per fraud cell, 8 per legit cell); real scams are far more varied. Test legit set is dominated by a handful of templates (e.g. "Welcome to … NID") → FPR numbers are noisy.
2. Banglish spelling variation is limited to what the author wrote.
3. No temporal test set (all samples share one collection date).
4. Real datasets (public SMS-spam corpora, Bangla phishing sets) have **not** been downloaded yet — see `docs/04_research_and_datasets_status.md`.
