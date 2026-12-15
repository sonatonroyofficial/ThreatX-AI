# ThreatX AI — Phase 1: Architecture Audit & Gap Analysis

Branch: `feat/final-polish-ml` (backup of working state = `main` @ af889d8).

## Existing architecture
- **Frontend + backend**: Next.js 15 (App Router, TypeScript). API routes under `app/api/*` (scan/message, scan/url, scan/image, reports, admin/*, docs/*).
- **Database**: MongoDB Atlas (`threatx`): `scans` (metadata only), `reports`, `docs`. Connection verified working.
- **Detection** (`lib/analyze.ts`, `lib/server/engine.ts`):
  1. Regex rule engine (11 rules, EN/BN/Banglish keywords, additive weights).
  2. URL heuristics (shorteners, risky TLDs, punycode, brand look-alikes).
  3. Google Web Risk threat intel (only if `WEB_RISK_API_KEY` set).
  4. OpenAI contextual LLM (only if `OPENAI_API_KEY` set), schema-validated, evidence phrase must exist in message.
  5. Score fusion → 4 risk levels (high / suspicious / verify / none).
- **Reports/moderation**: `reports` collection, hash-deduped, status pending/approved/rejected/more-info, admin panel.

## Where it depends on keywords (weaknesses)
| Component | Weakness |
|---|---|
| `MESSAGE_RULES` | Pure regex; paraphrases / spelling variants of Banglish evade it; "mfs" rule fires on every bank mention (false-positive risk). |
| Banglish detection | Fixed 15-word list. |
| Score fusion | Hand-set weights, no calibration, no measured accuracy. |
| **No trained ML classifier** | Roadmap Model A/B missing. |
| Reports | No PII masking, no campaign clustering, no label/dataset/model versioning, no retraining loop. |
| Security | In-memory rate limit (resets per instance); no SSRF-safe URL fetch (none done — good); no audit log. |
| Evaluation | **No test set, no measured metrics.** |

## Upgrade plan (what this branch does)
1. `ml/` — reproducible pipeline: master dataset → preprocessing → TF-IDF baselines → evaluation (keyword vs ML vs hybrid) on a held-out, campaign-disjoint test set.
2. Export best model to JSON (TF-IDF vocab + linear weights) so the Next.js server can score **without a Python service**.
3. `lib/server/mlModel.ts` — ML classifier component wired into `engine.ts` as an independent evidence source (rules + ML + URL/threat intel + LLM).
4. Reports upgraded: PII masking, campaign clustering, moderator labels, candidate-training export (verified only).
5. Docs: research plan, dataset documentation, evaluation report, demo script.

## Components to modify
`lib/server/engine.ts`, `lib/server/repo.ts`, `types/index.ts`, `app/api/reports/route.ts`, admin panel; new `lib/server/mlModel.ts`, `lib/server/pii.ts`, `lib/server/campaigns.ts`, `ml/**`.

## Honesty constraints carried through
- No fabricated papers/DOIs/metrics. Anything not verified is marked as such.
- Seed dataset is **author-written/synthetic** and labelled as such; results on it are *not* real-world accuracy.
