"""Phases 5 & 11 - train baselines, compare against the existing keyword detector, export best model.

Protocol: train on `train`, choose model on `val`, report ONCE on `test`.
Splits are by campaign/template (no template appears in two splits) => test measures unseen scam variations.
Binary target: fraud vs legitimate. 'Alert' for keyword detector = score >= 30 (suspicious or high), matching the app.
"""
import json, re, time, pathlib, sys
import numpy as np, pandas as pd, joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).parent
df = pd.read_csv(HERE / "data" / "master_dataset.csv", encoding="utf-8-sig")
df["y"] = (df.fraud_status == "fraud").astype(int)
tr, va, te = (df[df.split == s].reset_index(drop=True) for s in ("train", "val", "test"))

# ---- Version A: existing keyword detector (exact regexes from lib/analyze.ts) ----
rules = [(r["id"], r["weight"], re.compile(r["source"], re.I)) for r in json.load(open(HERE / "data" / "keyword_rules.json", encoding="utf-8"))]
def kw_score(t): return min(100, sum(w for _, w, rx in rules if rx.search(t)))
def kw_pred(texts): return np.array([kw_score(t) >= 30 for t in texts]).astype(int)

def metrics(y, p):
    a = accuracy_score(y, p); pr, rc, f1, _ = precision_recall_fscore_support(y, p, average="binary", zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y, p, labels=[0, 1]).ravel()
    return dict(n=len(y), accuracy=a, precision=pr, recall=rc, f1=f1, fpr=fp / max(1, fp + tn), tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp))

results = {}
def record(name, split, d, p, lat=None):
    m = metrics(d.y.values, p); m["latency_ms"] = lat
    results.setdefault(name, {})[split] = m
    for lang in ("bn", "en", "banglish"):
        s = d.language == lang; results[name][f"{split}_{lang}"] = metrics(d.y.values[s], p[s])
    cat = {}
    for c, g in d.groupby("fraud_category"):
        idx = g.index; cat[c] = dict(n=len(g), recall_or_specificity=float((p[idx] == g.y.values).mean()))
    results[name][f"{split}_per_category"] = cat

for nm, d in (("val", va), ("test", te)):
    t0 = time.perf_counter(); p = kw_pred(d.message_text); lat = (time.perf_counter() - t0) / len(d) * 1000
    record("A_keyword_existing", nm, d, p, lat)

# ---- Version B: ML baselines ----
def vec(kind):
    if kind == "char": return TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, max_features=30000, sublinear_tf=True)
    return TfidfVectorizer(analyzer="word", ngram_range=(1, 2), min_df=2, sublinear_tf=True, token_pattern=r"(?u)[\wঀ-৿]+")
models = {"B1_tfidf_char_LogReg": ("char", lambda: LogisticRegression(C=10, max_iter=2000, class_weight="balanced")),
          "B2_tfidf_word_LogReg": ("word", lambda: LogisticRegression(C=10, max_iter=2000, class_weight="balanced")),
          "B3_tfidf_char_LinearSVM": ("char", lambda: LinearSVC(C=1, class_weight="balanced")),
          "B4_tfidf_word_NaiveBayes": ("word", lambda: MultinomialNB(alpha=0.3))}
fitted = {}
for name, (kind, mk) in models.items():
    v = vec(kind); Xtr = v.fit_transform(tr.message_text); clf = mk().fit(Xtr, tr.y)
    for nm, d in (("val", va), ("test", te)):
        t0 = time.perf_counter(); X = v.transform(d.message_text); p = clf.predict(X); lat = (time.perf_counter() - t0) / len(d) * 1000
        record(name, nm, d, p, lat)
    fitted[name] = (v, clf)

# ---- selection on VALIDATION only ----
best = max(models, key=lambda n: results[n]["val"]["recall"] - results[n]["val"]["fpr"])  # Youden J on VALIDATION: reward catching scams AND penalise false alarms
print("Selected on validation Youden J (recall - FPR):", best)

print(f"\n{'model':28s} {'split':5s} {'acc':>6s} {'prec':>6s} {'rec':>6s} {'f1':>6s} {'FPR':>6s} {'ms/msg':>7s}")
for n in results:
    for s in ("val", "test"):
        m = results[n][s]; print(f"{n:28s} {s:5s} {m['accuracy']:.3f} {m['precision']:.3f} {m['recall']:.3f} {m['f1']:.3f} {m['fpr']:.3f} {m['latency_ms']:.3f}")
print("\nPer-language TEST F1 / recall / FPR")
for n in results:
    print(n, {l: (round(results[n][f"test_{l}"]["f1"], 3), round(results[n][f"test_{l}"]["recall"], 3), round(results[n][f"test_{l}"]["fpr"], 3)) for l in ("bn", "en", "banglish")})

# ---- retrain selected model on train+val for production, export for Node ----
v, clf = fitted[best]
full = pd.concat([tr, va]); vF = vec(models[best][0]); XF = vF.fit_transform(full.message_text); cF = models[best][1]().fit(XF, full.y)
art = HERE / "artifacts"; art.mkdir(exist_ok=True)
joblib.dump((vF, cF), art / "model_v1.joblib")
(HERE / "results.json").write_text(json.dumps(dict(selected=best, results=results), indent=1, default=float), encoding="utf-8")
if hasattr(cF, "coef_"):
    vocab = {k: int(i) for k, i in vF.vocabulary_.items()}
    kind = models[best][0]
    out = dict(version="v1", kind="tfidf_char_wb_2_5" if kind == "char" else "tfidf_word_1_2", analyzer=kind, selected=best, vocab=vocab,
               idf=[round(float(x), 5) for x in vF.idf_], coef=[round(float(x), 5) for x in cF.coef_[0]], intercept=float(cF.intercept_[0]),
               prob=best.endswith("LogReg"), trained_on="synthetic_seed_v1 (train+val)", note="Research prototype - validated only on a synthetic campaign-held-out test set")
    pathlib.Path(HERE.parent / "lib" / "server" / "model_v1.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    # parity fixtures for the Node scorer
    fx = [t for t in te.message_text.sample(12, random_state=1)]
    fp = (cF.predict_proba(vF.transform(fx))[:, 1] if out["prob"] else cF.decision_function(vF.transform(fx)))
    (HERE / "data" / "parity_fixtures.json").write_text(json.dumps([dict(text=t, p=float(x)) for t, x in zip(fx, fp)], ensure_ascii=False), encoding="utf-8")
    print("exported lib/server/model_v1.json", len(vocab), "features")
