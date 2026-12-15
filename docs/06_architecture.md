# ThreatX AI — architecture

```mermaid
flowchart LR
  U[User: message / URL / screenshot] --> V[Validation + rate limit]
  V --> L[Language detect + preprocessing]
  L --> E[URL + phone extraction]
  E --> R[Rule engine]
  E --> TI[Threat intel - Google Web Risk]
  L --> ML[ML classifier - TF-IDF + LogReg]
  L --> LLM[Contextual LLM - untrusted-input prompt]
  R & ML & TI & LLM --> F[Evidence fusion - ML-led, rules cannot override a benign ML verdict]
  F --> O[Risk category + evidence + limitations]
  O --> DB[(MongoDB: scans metadata only)]
  U2[User report] --> P[PII masking + hash dedupe + campaign key]
  P --> Q[(reports: pending)]
  Q --> M[Admin moderation + trusted label]
  M --> C[Verified candidates]
  C --> RT[ml/retrain.py - gated, versioned, manual]
  RT --> ML
  Q --> CI[Campaign intelligence]
```

Key safeguards: reports never train the model directly; only approved + moderator-labelled + masked samples become candidates; a challenger model is deployed only if F1 and false-alarm rate do not regress on the fixed test split; every moderator action is written to `audit_logs`.
