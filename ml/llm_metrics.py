import json, sys, numpy as np, pandas as pd, pathlib
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).parent; SPLIT = sys.argv[1]
t = pd.DataFrame(json.load(open(H / "data" / f"{SPLIT}_split.json", encoding="utf-8"))); r = json.load(open(H / f"llm_eval_results_{SPLIT}.json"))
t["risk"] = t.sample_id.map(lambda s: r[s]["risk"]); t["y"] = (t.fraud_status == "fraud").astype(int); t["p"] = t.risk.isin(["high", "suspicious"]).astype(int)
def m(d):
    pr, rc, f1, _ = precision_recall_fscore_support(d.y, d.p, average="binary", zero_division=0); tn, fp, fn, tp = confusion_matrix(d.y, d.p, labels=[0, 1]).ravel()
    return dict(n=len(d), precision=round(pr, 3), recall=round(rc, 3), f1=round(f1, 3), fpr=round(fp / (fp + tn), 3), fp=int(fp), fn=int(fn))
out = {"overall": m(t)}; out["by_language"] = {l: m(g) for l, g in t.groupby("language")}
out["risk_distribution_legit"] = t[t.y == 0].risk.value_counts().to_dict(); out["risk_distribution_fraud"] = t[t.y == 1].risk.value_counts().to_dict()
out["legit_flagged_by_category"] = t[(t.y == 0) & (t.p == 1)].fraud_category.value_counts().to_dict()
out["missed_fraud_by_category"] = t[(t.y == 1) & (t.p == 0)].fraud_category.value_counts().to_dict()
out["avg_latency_ms"] = int(np.mean([v["ms"] for v in r.values()]))
json.dump(out, open(H / f"llm_eval_summary_{SPLIT}.json", "w"), indent=1); print(json.dumps(out, indent=1, ensure_ascii=False))
