# API summary & competition demo script

## API
| Endpoint | Auth | Purpose |
|---|---|---|
| POST `/api/scan/message` `{text}` | none, rate-limited 15/min/IP | rules + **ML** + URL/threat-intel + LLM → `risk_level, explanation, indicators[source], ml{probability,version}, limitations` |
| POST `/api/scan/url`, `/api/scan/image` | rate-limited | URL analysis / screenshot OCR then message pipeline |
| POST `/api/reports` | rate-limited 6/min | submit report → **PII-masked**, hash-deduped, campaign-keyed, status `pending` (never trains the model) |
| GET `/api/reports` | public | approved community alerts only |
| PATCH `/api/admin/reports` `{id,status}` or `{id,label,language}` | admin cookie | moderate / assign trusted label; every action audit-logged (`audit_logs`) |
| GET `/api/admin/campaigns` | admin | campaign groups (similarity only, not accusations) |
| GET `/api/admin/dataset` | admin | **verified + labelled + masked** training candidates (audit-logged) |

Retraining: `python ml/retrain.py --candidates candidates.json [--deploy]` → challenger vs production on a fixed test split, gate on F1 and FPR, version history in `ml/artifacts/registry.json`, rollback = switch `production`.

## 5-minute demo script
1. Paste Banglish "apnar bKash account bondho hoye jabe, OTP din" → High risk, explain evidence incl. "ML model" chip.
2. Paste a genuine bKash receipt and a "never share your OTP" bank notice → not flagged (shows false-alarm control).
3. Paste a *new* wording the system has never seen → still caught (campaign-held-out test).
4. Submit a report containing an email / OTP → show it is masked in admin.
5. Admin: approve + label a report → `/api/admin/dataset` shows it as a verified candidate; unverified ones absent.
6. Show `docs/03_evaluation_report.md` table: Keyword vs ML vs Hybrid on the same unseen set, per language — and state the synthetic-data caveat openly.
