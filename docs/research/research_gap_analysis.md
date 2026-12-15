# Research gap analysis

| Gap (evidence from the 50-paper corpus) | ThreatX response |
|---|---|
| Few Bangladesh-specific message-level scam detectors (12/50 mention Bangladesh/Bangla; most concern MFS adoption/risk) | Bangla + Banglish + English benchmark, MFS-focused categories |
| Romanized Bengali (Banglish) appears in only a handful of NLP records | Banglish templates in dataset; char/word TF-IDF robust to spelling |
| Evaluations on random splits of English public sets | Campaign-held-out split (unseen wording) + per-language reporting |
| Little on false alarms for legitimate warnings/receipts | Hard-negative legitimate class; FPR reported; ML-led fusion |
| Continual learning rare (2 paper) | Verified-label, gated, versioned batch retraining |
| Explainability seldom evaluated | Evidence phrases + source per indicator |
**Still unfilled by ThreatX:** real labelled Bangladeshi SMS corpus; temporal evaluation; transformer fine-tuning on Bangla.
