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

## Full engine (rules + ML + LLM, gpt-4o-mini) on the whole split — measured 2026-12-15
Scripts: `ml/llm_eval.cjs` (SPLIT=val|test), `ml/llm_metrics.py`. Synthetic messages only; Web Risk not configured. ~7.2 s/scan average (LLM latency).

| Run | Engine version | Recall | Precision | F1 | False-alarm rate |
|---|---|---|---|---|---|
| TEST (365) | v1: LLM-high cap only | 1.000 | 0.907 | 0.951 | **23.6%** (26 FP: 24 `legitimate_service`, 2 awareness) |
| VAL (379) | v2: + cap when LLM=medium and ML clearly benign | 1.000 | 0.874 | 0.933 | **19.0%** (31 FP: 29 awareness, 2 txn) |
| ML-only, same VAL | – | 0.852 | 0.939 | 0.893 | 7.4% |
| ML-only, same TEST | – | 0.914 | 0.959 | 0.936 | 9.1% |

**Reading it honestly**
- The full engine **never missed a fraud message** (recall 100% on both splits; ML-only missed 9–15%) but raises **2–3× more false alarms** than ML-only. It is a recall-first design; on this synthetic data the LLM over-flags legitimate bank/awareness notices.
- The v2 rule was written after seeing the TEST errors, so TEST is no longer a clean evaluation for v2; v2 was measured on VAL only (VAL also chose the ML model, so it is not a perfectly fresh set either). A truly clean number needs new, unseen data.
- Many false alarms land in "suspicious"/"verify" rather than "high" (VAL: 31 suspicious, 47 verify, 0 high on legit; TEST v1: 2 high). A UI that treats "verify" as low-key reduces user harm, but the alert-rate above counts "suspicious".
- No claim is made that the full hybrid beats ML-only on false alarms; it does on recall.
