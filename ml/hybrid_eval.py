"""Version C (offline part): existing rules + ML evidence fused exactly like lib/server/engine.ts
(ML adds 28 pts if P>=0.8, 16 pts if 0.5<=P<0.8; alert if total >= 30). LLM + threat-intel layers need API keys
and are NOT included here - so this is a lower bound for the full hybrid."""
import json, re, sys, pathlib, joblib, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).parent
df = pd.read_csv(H / "data" / "master_dataset.csv", encoding="utf-8-sig"); te = df[df.split == "test"].reset_index(drop=True); y = (te.fraud_status == "fraud").astype(int).values
rules = [(r["weight"], re.compile(r["source"], re.I)) for r in json.load(open(H / "data" / "keyword_rules.json", encoding="utf-8"))]
v, clf = joblib.load(H / "artifacts" / "model_v1.joblib")
P = clf.predict_proba(v.transform(te.message_text))[:, 1]
rs = np.array([min(100, sum(w for w, rx in rules if rx.search(t))) for t in te.message_text])
ml_pts = np.where(P >= 0.8, 28, np.where(P >= 0.5, 16, 0))
variants = {"A keyword only": rs >= 30, "B ML only": P >= 0.5, "C rules+ML fusion (no LLM/intel)": (np.minimum(100, rs + ml_pts) >= 30)}
out = {}
for n, p in variants.items():
    p = p.astype(int); pr, rc, f1, _ = precision_recall_fscore_support(y, p, average="binary", zero_division=0); tn, fp, fn, tp = confusion_matrix(y, p, labels=[0, 1]).ravel()
    row = dict(precision=pr, recall=rc, f1=f1, fpr=fp / (fp + tn), by_lang={})
    for l in ("bn", "en", "banglish"):
        s = (te.language == l).values; a, b, c, _ = precision_recall_fscore_support(y[s], p[s], average="binary", zero_division=0); t_, f_, _, _ = confusion_matrix(y[s], p[s], labels=[0, 1]).ravel()[[0, 1, 2, 3]]
        row["by_lang"][l] = dict(recall=b, f1=c, fpr=f_ / (f_ + t_))
    out[n] = row
    print(f"{n:36s} P={pr:.3f} R={rc:.3f} F1={f1:.3f} FPR={row['fpr']:.3f} | " + " ".join(f"{l}:F1={row['by_lang'][l]['f1']:.2f}/FPR={row['by_lang'][l]['fpr']:.2f}" for l in row["by_lang"]))
(H / "hybrid_results.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
# error analysis
err = te[(P >= 0.5) != (y == 1)][["message_text", "language", "fraud_category"]].head(12)
print("\nSample ML errors on test (for error analysis):"); print(err.to_string(max_colwidth=90))

# ---- Fusion v2: ML-led blend, tuned on VALIDATION only, reported on TEST ----
va = df[df.split == "val"].reset_index(drop=True); yv = (va.fraud_status == "fraud").astype(int).values
Pv = clf.predict_proba(v.transform(va.message_text))[:, 1]
rsv = np.array([min(100, sum(w for w, rx in rules if rx.search(t))) for t in va.message_text])
def J(yy, pp):
    tn, fp, fn, tp = confusion_matrix(yy, pp, labels=[0, 1]).ravel(); return tp / (tp + fn) - fp / (fp + tn)
best = max(((w, th) for w in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0) for th in range(25, 66, 5)), key=lambda x: J(yv, (x[0] * 100 * Pv + (1 - x[0]) * rsv >= x[1]).astype(int)))
w, th = best; p2 = (w * 100 * P + (1 - w) * rs >= th).astype(int)
pr, rc, f1, _ = precision_recall_fscore_support(y, p2, average="binary", zero_division=0); tn, fp, fn, tp = confusion_matrix(y, p2, labels=[0, 1]).ravel()
print(f"\nFusion v2 (w_ml={w}, alert>={th}, chosen on val): TEST P={pr:.3f} R={rc:.3f} F1={f1:.3f} FPR={fp/(fp+tn):.3f}")
json.dump(dict(w_ml=w, threshold=th, test=dict(precision=pr, recall=rc, f1=f1, fpr=fp / (fp + tn))), open(H / "fusion_params.json", "w"), indent=1, default=float)

# ---- Fusion v3 (principled, NOT tuned): ML leads; rules can only escalate when ML is not clearly benign ----
p3 = ((P >= 0.5) | ((rs >= 60) & (P >= 0.3))).astype(int)
pr, rc, f1, _ = precision_recall_fscore_support(y, p3, average="binary", zero_division=0); tn, fp, fn, tp = confusion_matrix(y, p3, labels=[0, 1]).ravel()
print(f"Fusion v3 ML-led (rules escalate only if P>=0.3): TEST P={pr:.3f} R={rc:.3f} F1={f1:.3f} FPR={fp/(fp+tn):.3f}")
