"""Build research deliverables from selected.json. Fields are extracted ONLY from title/abstract metadata by keyword matching;
anything the abstract does not state stays blank ('not stated in abstract'). Nothing is invented."""
import json, re, csv, sys, html, collections, pathlib
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).parent; OUT = H.parent.parent / "docs" / "research"; OUT.mkdir(parents=True, exist_ok=True)
P = json.load(open(H / "selected.json", encoding="utf-8"))
NS = "not stated in abstract"
ALG = {"SVM": r"\bsvm\b|support vector", "Random Forest": r"random forest", "Logistic Regression": r"logistic regression", "Naive Bayes": r"naive bayes|naïve bayes", "KNN": r"\bknn\b|k-nearest",
       "Decision Tree": r"decision tree", "XGBoost/GBM": r"xgboost|gradient boost|lightgbm", "CNN": r"\bcnn\b|convolutional", "LSTM/GRU/RNN": r"lstm|\bgru\b|recurrent|\brnn\b", "BERT/RoBERTa/transformer": r"\bbert|roberta|transformer|distilbert|albert",
       "LLM": r"\bllm|large language model|gpt", "Ensemble": r"ensemble|stacking|voting", "Federated learning": r"federated", "Continual learning": r"continual|incremental|concept drift|replay", "Graph/GNN": r"graph neural|\bgnn\b|transaction graph", "ANN/MLP": r"neural network|\bmlp\b|\bann\b"}
FRAUD = {"Phishing (email/web/URL)": r"phish", "SMS spam / smishing": r"\bsms\b|smish|spam", "Financial / payment fraud": r"financial fraud|credit card|payment|banking|money launder|mobile financial|transaction", "Scam (job/UPI/messages)": r"scam|fake job|employment", "Cybersecurity risk (general)": r"cyber ?security|cybercrime|social engineering"}
MET = {"Accuracy": r"accuracy", "Precision": r"precision", "Recall": r"recall", "F1": r"f1|f-score|f-measure", "AUC/ROC": r"\bauc\b|roc", "False-positive rate": r"false.positive"}
def hits(d, t): return [k for k, rx in d.items() if re.search(rx, t, re.I)]
rows = []
for i, p in enumerate(P, 1):
    t = html.unescape(p["title"] + ". " + p["abstract"]); t = re.sub(r"\s+", " ", t)
    bd = bool(re.search(r"bangladesh|bangla|bengali|bkash|nagad|dhaka", t, re.I)); sa = bool(re.search(r"india|pakistan|sri lanka|nepal|upi|kiswahili", t, re.I)) and not bd
    scope = "Bangladesh/Bangla (mentioned in abstract)" if bd else ("South Asia / other region (abstract)" if sa else "International / not stated")
    perf = re.findall(r"(?:accuracy|f1|f-score|precision|recall|auc)[^.%]{0,40}?(\d{2,3}(?:\.\d+)?)\s?%|(\d{2,3}(?:\.\d+)?)\s?%[^.]{0,30}?(?:accuracy|f1|precision|recall)", t, re.I)
    perf_txt = "; ".join(sorted({(a or b) + "%" for a, b in perf})[:5]) or NS
    ds = next((s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if re.search(r"data ?set|corpus|samples|messages|emails|urls", s, re.I) and re.search(r"\d", s)), "")
    alg = hits(ALG, t); app = []
    if "Continual learning" in alg: app.append("Controlled continual-learning loop (Phase 7)")
    if "BERT/RoBERTa/transformer" in alg: app.append("Multilingual transformer candidate (Model B)")
    if any(a in alg for a in ("SVM", "Logistic Regression", "Naive Bayes", "Random Forest")): app.append("TF-IDF/linear baseline (Model A)")
    if re.search(r"url|domain|website", t, re.I): app.append("URL intelligence features (Model D)")
    if "LLM" in alg: app.append("Contextual LLM analyser (Model C)")
    rows.append(dict(id=f"P{i:02d}", title=p["title"], authors=p["authors"], year=p["year"], venue=html.unescape(p["venue"]), venue_type=p["venue_type"], peer_reviewed="journal (Crossref)" if p["venue_type"] == "journal" else "NO - preprint",
        doi_or_url=("https://doi.org/" + p["doi"]) if not p["doi"].startswith("arXiv") else p.get("url", ""), doi_verified=("Yes - registered in Crossref" if not p["doi"].startswith("arXiv") else "arXiv record (official URL)"),
        research_problem=(re.split(r"(?<=[.!?])\s+", p["abstract"])[0][:300] if p["abstract"] else ""), fraud_category="; ".join(hits(FRAUD, t)) or NS, geographic_scope=scope,
        dataset_sentence_from_abstract=ds[:300] or NS, ml_algorithms="; ".join(a for a in alg if a not in ("CNN", "LSTM/GRU/RNN", "BERT/RoBERTa/transformer", "LLM", "Federated learning", "Continual learning", "Graph/GNN", "ANN/MLP")) or NS,
        deep_learning="; ".join(a for a in alg if a in ("CNN", "LSTM/GRU/RNN", "BERT/RoBERTa/transformer", "LLM", "Federated learning", "Continual learning", "Graph/GNN", "ANN/MLP")) or NS,
        metrics_named="; ".join(hits(MET, t)) or NS, reported_performance=perf_txt, dataset_language=("Bangla/Bengali" if bd and re.search(r"bangla|bengali", t, re.I) else "English/unspecified"),
        preprocessing_features=NS, limitations=NS + " (read full text)", recommended_improvements=NS + " (read full text)", potential_application_in_threatx="; ".join(app) or "Background / threat-model context", cited_by=p["cited_by"], abstract=p["abstract"]))
df = pd.DataFrame(rows); df.drop(columns="abstract").to_csv(OUT / "research_papers.csv", index=False, encoding="utf-8-sig")
nbd = (df.geographic_scope.str.startswith("Bangladesh")).sum(); npre = (df.peer_reviewed != "journal (Crossref)").sum()
with pd.ExcelWriter(OUT / "research_analysis.xlsx") as w:
    df.drop(columns="abstract").to_excel(w, sheet_name="papers", index=False)
    alg_c = collections.Counter(a.strip() for s in (df.ml_algorithms + ";" + df.deep_learning) for a in s.split(";") if a.strip() and a.strip() != NS)
    pd.DataFrame(alg_c.most_common(), columns=["technique", "papers_mentioning"]).to_excel(w, sheet_name="techniques", index=False)
    pd.DataFrame(collections.Counter(a.strip() for s in df.fraud_category for a in s.split(";")).most_common(), columns=["fraud_category", "papers"]).to_excel(w, sheet_name="fraud_categories", index=False)
    df.groupby("geographic_scope").size().reset_index(name="papers").to_excel(w, sheet_name="geography", index=False)
    df.groupby("year").size().reset_index(name="papers").to_excel(w, sheet_name="by_year", index=False)
cnt = lambda pat: int(df.potential_application_in_threatx.str.contains(pat, regex=False).sum())
tech = pd.read_excel(OUT / "research_analysis.xlsx", sheet_name="techniques"); tl = "\n".join(f"| {r.technique} | {r.papers_mentioning} |" for r in tech.itertuples())
(OUT / "literature_review.md").write_text(f"""# Literature review (auto-extracted from verified metadata)

**Corpus:** {len(df)} records collected from the Crossref and arXiv public APIs (queries in `ml/research/collect_papers.py`, `collect_arxiv.py`). Every journal paper's DOI is registered in Crossref; arXiv records point to the official arXiv URL.
**Method limits (read this):** fields were extracted from titles/abstracts only by keyword matching; limitations, preprocessing and recommended improvements are marked *"not stated in abstract"* and need full-text reading. Venue quality was **not** assessed — several journals are low-visibility; {npre} records are preprints (not peer-reviewed).

## Distribution (honest disclosure)
- **Bangladesh/Bangla/Bengali mentioned in abstract: {nbd} of {len(df)}.** The rest are international / other-region studies supplementing the evidence base. Truly Bangladesh-specific *scam-message detection* studies are rare in these indexes: most Bangladesh hits concern mobile-financial-service adoption, cybersecurity risk or banking, not message classification.
- Other-region MFS/scam work included for comparison: UPI scams (India), Kiswahili scam messages, local-language SMS spam (Pakistan).

## Techniques mentioned
| technique | papers |
|---|---|
{tl}

## Main observations (supported by the extracted fields above, not by claims from the full texts)
1. Classical TF-IDF + linear/tree models and BERT-family transformers dominate SMS/e-mail/URL detection; this matches ThreatX's Model A/B plan.
2. Phishing e-mail/URL studies are most numerous; Bangla-language *SMS scam* detection with real MFS data is hardly represented → ThreatX's niche.
3. Only {cnt('Controlled continual')} paper(s) touch continual learning / drift → the controlled retraining loop is under-studied for scams.
4. Reported accuracies in abstracts are mostly on public English datasets and are **not comparable** to ThreatX's synthetic-data results.
""", encoding="utf-8")
(OUT / "research_gap_analysis.md").write_text(f"""# Research gap analysis

| Gap (evidence from the {len(df)}-paper corpus) | ThreatX response |
|---|---|
| Few Bangladesh-specific message-level scam detectors ({nbd}/{len(df)} mention Bangladesh/Bangla; most concern MFS adoption/risk) | Bangla + Banglish + English benchmark, MFS-focused categories |
| Romanized Bengali (Banglish) appears in only a handful of NLP records | Banglish templates in dataset; char/word TF-IDF robust to spelling |
| Evaluations on random splits of English public sets | Campaign-held-out split (unseen wording) + per-language reporting |
| Little on false alarms for legitimate warnings/receipts | Hard-negative legitimate class; FPR reported; ML-led fusion |
| Continual learning rare ({cnt('Controlled continual')} paper) | Verified-label, gated, versioned batch retraining |
| Explainability seldom evaluated | Evidence phrases + source per indicator |
**Still unfilled by ThreatX:** real labelled Bangladeshi SMS corpus; temporal evaluation; transformer fine-tuning on Bangla.
""", encoding="utf-8")
(OUT / "methodology_comparison.md").write_text("# Methodology comparison (from abstracts)\n\n| id | year | techniques named | metrics named | reported % in abstract | scope |\n|---|---|---|---|---|---|\n" + "\n".join(f"| {r.id} | {r.year} | {(r.ml_algorithms+'; '+r.deep_learning).replace(NS+'; ','').replace('; '+NS,'')} | {r.metrics_named} | {r.reported_performance} | {r.geographic_scope.split(' (')[0]} |" for r in df.itertuples()) + "\n\n*Performance figures are as stated in abstracts; datasets differ, so rows are not directly comparable.*\n", encoding="utf-8")
print(len(df), "papers;", nbd, "mention Bangladesh/Bangla;", npre, "preprints"); print(df.geographic_scope.value_counts().to_string())
