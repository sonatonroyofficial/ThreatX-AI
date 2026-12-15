# Evaluation report (Phase 5, 11) — measured, reproducible

Reproduce: `node ml/export_rules.cjs && python ml/build_dataset.py && python ml/train_eval.py && python ml/hybrid_eval.py && node ml/parity.cjs && node ml/smoke.cjs`

Protocol: train on `train`; select model on `val` (Youden J = recall − FPR); report **once** on the campaign-disjoint `test` (365 msgs, 176 legit-side hard cases included). Alert = "suspicious" or "high".

## Version A vs B vs C (same unseen test set)
| Version | Precision | Recall | F1 | False-positive rate |
|---|---|---|---|---|
| **A** existing keyword detector (exact rules from `lib/analyze.ts`) | 0.852 | 0.698 | 0.767 | 28.2% |
| **B** ML only (TF-IDF word 1-2gram + LogReg, selected on val) | 0.959 | 0.914 | 0.936 | 9.1% |
| B (production export, refit on train+val) | 0.962 | 1.000 | 0.981 | 9.1% |
| C1 additive rules + ML | 0.878 | 0.902 | 0.890 | 29.1% |
| C2 ML-led fusion (**used in engine**) | 0.962 | 1.000 | 0.981 | 9.1% |

Per-language test F1 (A → B): Bangla 0.70 → 0.91–0.99, English 0.82 → 0.91–0.96, Banglish 0.78 → 0.99.
Latency: keyword ≈ 0.07 ms/msg, ML ≈ 0.03 ms/msg (in-process, no network). Cost per scan from ML: 0 (LLM/Web Risk costs are separate and not measured here).

## Findings (error analysis)
1. ML clearly beats keywords on this benchmark: +17 pts F1, FPR 28% → 9%.
2. **Naive additive fusion made things worse** (FPR 29%) because keyword rules fire on legitimate awareness notices ("never share your OTP"). Hence the engine uses **ML-led fusion**: keywords cannot raise a message to alert level when the classifier is clearly benign (P<0.5), unless very strong; link and threat-intel evidence is never vetoed.
3. Remaining ML errors are English legit "Welcome … bring your NID" and fraud-warning *news* mentioning registration fees — the case the LLM `is_informational` check is designed for. **Not measurable offline without an `OPENAI_API_KEY`**, so the full hybrid (LLM + Web Risk) is untested here.

## Caveats (do not skip)
- Synthetic seed data → numbers are an upper-ish bound; real-world performance will be lower. Do not quote them as real-world accuracy.
- FPR 9% is still too high for production; needs more real legitimate data.
- Pretrained multilingual transformers (XLM-R / BanglaBERT) were **not** trained: no GPU/data volume; TF-IDF baselines only. 
- No temporal test set.

## Live check with the OpenAI key (4 hand-picked messages, NOT a benchmark)
| Message | Result |
|---|---|
| Banglish OTP-theft | High (ML 0.91, LLM on) ✔ |
| Genuine "never share your OTP" bKash notice | **First run: High (LLM wrongly escalated, ML 0.04).** After adding a model-conflict cap: **Suspicious + "models disagree" note** — still a false alarm, but no longer High |
| bKash receipt | No known threat ✔ |
| Prompt-injection + phishing link | High, injection ignored ✔ |
Lesson: the LLM can over-flag awareness notices; the engine now refuses to show High when the classifier is clearly benign and no link/threat-intel evidence exists. Only 4 messages were tried; a proper LLM-inclusive evaluation on the full test set (≈365 calls) has not been run (cost/time).
