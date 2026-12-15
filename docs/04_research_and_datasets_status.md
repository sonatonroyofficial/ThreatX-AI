# Research papers & datasets — STATUS

## Papers — DONE (with stated limits)
`docs/research/`: research_papers.csv, research_analysis.xlsx, literature_review.md, research_gap_analysis.md, methodology_comparison.md.
- 50 real records from the Crossref + arXiv public APIs (scripts in `ml/research/`). 42 journal articles with Crossref-registered DOIs, 8 arXiv preprints (not peer-reviewed, flagged).
- Only **12 of 50** mention Bangladesh/Bangla/Bengali; most of those concern mobile-financial-service risk, not message classification. The remainder are international/other-region studies — disclosed, as the roadmap requires.
- Fields come from titles/abstracts by keyword matching. Dataset details, limitations, preprocessing and improvements are marked "not stated in abstract" — they need full-text reading. Journal quality was not assessed.
- OpenAlex was tried first but its shared free quota was exhausted (HTTP 429); getting a key would require sending the user's email, which was not done.

## Datasets — inventory DONE, downloads NOT done
`docs/research/dataset_inventory.csv`. Nothing was downloaded: each download needs the user's explicit approval. No public Bangla/Banglish scam-SMS corpus was found; the synthetic seed remains the interim source.
