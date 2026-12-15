"""Phase 7 - CONTROLLED retraining. Human-triggered batch job; never runs automatically on raw reports.

usage: python ml/retrain.py [--candidates candidates.json] [--deploy]
 - candidates.json = output of GET /api/admin/dataset (moderator-verified, PII-masked only)
 - trains challenger on train+val+verified candidates, evaluates challenger AND current production on the SAME fixed test split
 - gate: challenger must have F1 >= prod F1 - 0.005 AND FPR <= prod FPR (no extra false alarms)
 - writes ml/artifacts/registry.json (version history + metrics). --deploy only copies if the gate passes. Rollback = set 'production' to an older version.
"""
import json, sys, pathlib, argparse, datetime, joblib, numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, confusion_matrix
ap = argparse.ArgumentParser(); ap.add_argument("--candidates"); ap.add_argument("--deploy", action="store_true"); a = ap.parse_args()
H = pathlib.Path(__file__).parent; ART = H / "artifacts"; ART.mkdir(exist_ok=True)
df = pd.read_csv(H / "data" / "master_dataset.csv", encoding="utf-8-sig")
train = df[df.split.isin(["train", "val"])]; test = df[df.split == "test"]
n_new = 0
if a.candidates:
    c = pd.DataFrame(json.load(open(a.candidates, encoding="utf-8"))["items"])
    c = c[c.verification_status == "moderator_verified"]; c = c[~c.message_text.str.lower().isin(set(df.message_text.str.lower()))]  # dedupe vs master
    train = pd.concat([train, c], ignore_index=True); n_new = len(c)
y = lambda d: (d.fraud_status == "fraud").astype(int).values
def fit(d):
    v = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), min_df=2, sublinear_tf=True, token_pattern=r"(?u)[\w\u0980-\u09FF]+"); X = v.fit_transform(d.message_text)
    return v, LogisticRegression(C=10, max_iter=2000, class_weight="balanced").fit(X, y(d))
def ev(m):
    p = m[1].predict(m[0].transform(test.message_text)); tn, fp, fn, tp = confusion_matrix(y(test), p, labels=[0, 1]).ravel(); return dict(f1=float(f1_score(y(test), p)), fpr=float(fp / (fp + tn)))
reg_p = ART / "registry.json"; reg = json.load(open(reg_p)) if reg_p.exists() else dict(production="v1", versions={})
prod = joblib.load(ART / f"model_{reg['production']}.joblib"); pm = ev(prod)
ver = f"v{len(reg['versions']) + 2}" if reg["versions"] else "v2"; ch = fit(train); cm = ev(ch)
ok = cm["f1"] >= pm["f1"] - 0.005 and cm["fpr"] <= pm["fpr"] + 1e-9
reg["versions"][ver] = dict(trained_at=datetime.datetime.now().isoformat(timespec="seconds"), train_rows=len(train), verified_new_samples=n_new, metrics=cm, production_metrics=pm, gate_passed=bool(ok), deployed=False)
joblib.dump(ch, ART / f"model_{ver}.joblib")
print(f"production {reg['production']}: {pm}\nchallenger {ver}: {cm}\ngate {'PASSED' if ok else 'FAILED - not deployable'}")
if a.deploy and ok:
    reg["production"] = ver; reg["versions"][ver]["deployed"] = True; print("promoted", ver, "- re-run ml/train_eval.py export or copy weights to lib/server before shipping")
elif a.deploy: print("deploy refused: gate failed")
reg_p.write_text(json.dumps(reg, indent=1), encoding="utf-8")
