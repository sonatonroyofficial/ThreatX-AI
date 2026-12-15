import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
cr = json.load(open("candidates.json", encoding="utf-8")); ax = json.load(open("arxiv_candidates.json", encoding="utf-8"))
bd = re.compile(r"bangladesh|bangla|bengali|bkash|nagad|dhaka", re.I)
core = re.compile(r"fraud|scam|phish|spam|social engineering|smishing|malicious url|cybercrime", re.I)
ml = re.compile(r"machine learning|deep learning|neural|transformer|bert|nlp|natural language|classif|detect|llm|language model", re.I)
# Bangladesh / Bangla-specific, fraud-or-text-security relevant (explicit, reviewed by title)
BD_PICK = ["Multilingual Financial Fraud Detection", "Explainable and Adaptive Machine Learning for Fraud Risk Detection in Bangladesh", "Fraud Mitigation, Usability Challenges", "AI Fraud Detection, Privacy Safeguards",
           "Assessing user-perceived cybersecurity risks", "CYBERSECURITY CHALLENGES IN DIGITAL ISLAMIC BANKING", "Comparative Study of Machine Learning Classifiers for Different Language Spam SMS",
           "Decision Models on Bengali", "Modeling Romanized Hindi and Bengali", "Bengali Fake Reviews", "Fusion of context-aware based BanglaBERT", "Desi Agent", "Can Features for Phishing URL Detection Be Trusted"]
pool = {p["doi"]: p for p in cr + ax}
sel = []
for key in BD_PICK:
    m = [p for p in pool.values() if key.lower() in p["title"].lower()]
    if m: sel.append(m[0])
    else: print("missing", key)
have = {p["doi"] for p in sel}
def score(p):
    t = p["title"] + " " + p["abstract"][:800]
    s = 3 * len(core.findall(p["title"])) + len(core.findall(t)) + len(ml.findall(t)) + min(p["cited_by"], 200) / 40
    return s if len(p["abstract"]) > 250 and core.search(p["title"]) and ml.search(t) else -1
by_q = {}
for p in cr:
    if p["doi"] in have or p["group"] != "INT": continue
    by_q.setdefault(p["query"], []).append(p)
ranked = {q: sorted(v, key=score, reverse=True) for q, v in by_q.items()}
i = 0
while len(sel) < 50 and any(ranked.values()):
    for q in list(ranked):
        while ranked[q] and (score(ranked[q][0]) < 0 or ranked[q][0]["doi"] in have or any(ranked[q][0]["title"].lower()[:60] == s["title"].lower()[:60] for s in sel)): ranked[q].pop(0)
        if ranked[q] and len(sel) < 50:
            p = ranked[q].pop(0); sel.append(p); have.add(p["doi"])
print(len(sel))
for p in sel: print(("BD " if bd.search(p["title"] + p["abstract"]) else "INT"), p["year"], p["title"][:95], "|", p["venue"][:30])
json.dump(sel, open("selected.json", "w", encoding="utf-8"), ensure_ascii=False)
