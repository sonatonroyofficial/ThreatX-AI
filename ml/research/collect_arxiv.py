"""arXiv supplement (official arxiv.org URLs; preprints, flagged as such)."""
import urllib.request, urllib.parse, re, json, time, html, sys
sys.stdout.reconfigure(encoding="utf-8")
qs = ['all:"Bangla" AND (all:spam OR all:phishing OR all:fraud OR all:scam)', 'all:"Bengali" AND (all:spam OR all:phishing OR all:fraud)', 'all:Bangladesh AND (all:fraud OR all:phishing OR all:scam)',
      'all:"Bangla" AND all:"hate speech" ', 'all:"romanized" AND all:Bengali']
out = []; seen = set()
for q in qs:
    u = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": q, "max_results": 12})
    try: x = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script"}), timeout=40).read().decode("utf8")
    except Exception as e: print("fail", e); continue
    for e in re.findall(r"<entry>(.*?)</entry>", x, re.S):
        g = lambda t: html.unescape(re.sub(r"\s+", " ", (re.search(rf"<{t}>(.*?)</{t}>", e, re.S) or [0, ""])[1])).strip()
        idu = g("id")
        if idu in seen: continue
        seen.add(idu)
        out.append(dict(group="BD", query=q, title=g("title"), authors="; ".join(re.findall(r"<name>(.*?)</name>", e)[:6]), year=int(g("published")[:4]), venue="arXiv preprint", venue_type="preprint", doi=idu.replace("http://arxiv.org/abs/", "arXiv:"), url=idu, cited_by=0, abstract=g("summary"), author_countries=""))
    time.sleep(3)
json.dump(out, open("arxiv_candidates.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(out))
for p in out: print(p["year"], p["title"][:100])
