"""Collect REAL papers from OpenAlex, verify each DOI resolves in Crossref, record only what the metadata/abstract supports.
Unknown fields stay blank - nothing is guessed. Re-run to refresh."""
import json, urllib.request, urllib.parse, time, csv, re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).parent
Q = [("BD", "mobile financial services fraud Bangladesh"), ("BD", "bKash Nagad fraud scam"), ("BD", "Bangla phishing spam SMS detection"),
     ("BD", "cybercrime online financial fraud Bangladesh"), ("BD", "Bangla text classification deep learning"), ("BD", "social engineering Bangladesh"),
     ("BD", "digital financial fraud Bangladesh banking"),
     ("INT", "multilingual phishing detection transformer"), ("INT", "SMS spam detection deep learning"), ("INT", "malicious URL detection machine learning"),
     ("INT", "social engineering attack detection natural language processing"), ("INT", "BERT phishing email detection"),
     ("INT", "continual learning text classification incremental"), ("INT", "scam message detection large language model"),
     ("INT", "fraud detection deep learning review"), ("INT", "phishing website detection domain reputation lookalike"),
     ("INT", "mobile money fraud detection"), ("INT", "fake job scam detection"), ("INT", "Banglish romanized Bengali transliteration text classification")]
def get(u):
    for _ in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script"}), timeout=40))
        except Exception as e: err = e; time.sleep(2)
    print("fail", u[:90], err); return None
def abstract(w):
    ii = w.get("abstract_inverted_index")
    if not ii: return ""
    pos = sorted((p, k) for k, v in ii.items() for p in v); return " ".join(k for _, k in pos)
import html
def strip(x): return html.unescape(re.sub(r"<[^>]+>", " ", x or "")).strip()
seen, out = set(), []
for grp, q in Q:
    d = get("https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": q, "rows": 30, "filter": "type:journal-article,from-pub-date:2012-01-01,has-abstract:true",
        "select": "DOI,title,author,issued,container-title,abstract,is-referenced-by-count,type,publisher"}))
    for w in ((d or {}).get("message", {}).get("items", [])):
        doi = (w.get("DOI") or "").lower()
        if not doi or doi in seen or not w.get("title"): continue
        seen.add(doi); au = w.get("author", []); yr = (w.get("issued", {}).get("date-parts") or [[None]])[0][0]
        out.append(dict(group=grp, query=q, title=strip(w["title"][0]), authors="; ".join((a.get("given", "") + " " + a.get("family", "")).strip() for a in au[:6]) + (" et al." if len(au) > 6 else ""),
            year=yr, venue=(w.get("container-title") or [""])[0], venue_type="journal", doi=doi, cited_by=w.get("is-referenced-by-count", 0), abstract=strip(w.get("abstract")), author_countries=""))
    time.sleep(1)
print("candidates", len(out))
json.dump(out, open(H / "candidates.json", "w", encoding="utf-8"), ensure_ascii=False)
