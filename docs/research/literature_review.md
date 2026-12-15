# Literature review (auto-extracted from verified metadata)

**Corpus:** 50 records collected from the Crossref and arXiv public APIs (queries in `ml/research/collect_papers.py`, `collect_arxiv.py`). Every journal paper's DOI is registered in Crossref; arXiv records point to the official arXiv URL.
**Method limits (read this):** fields were extracted from titles/abstracts only by keyword matching; limitations, preprocessing and recommended improvements are marked *"not stated in abstract"* and need full-text reading. Venue quality was **not** assessed — several journals are low-visibility; 8 records are preprints (not peer-reviewed).

## Distribution (honest disclosure)
- **Bangladesh/Bangla/Bengali mentioned in abstract: 12 of 50.** The rest are international / other-region studies supplementing the evidence base. Truly Bangladesh-specific *scam-message detection* studies are rare in these indexes: most Bangladesh hits concern mobile-financial-service adoption, cybersecurity risk or banking, not message classification.
- Other-region MFS/scam work included for comparison: UPI scams (India), Kiswahili scam messages, local-language SMS spam (Pakistan).

## Techniques mentioned
| technique | papers |
|---|---|
| BERT/RoBERTa/transformer | 14 |
| Random Forest | 12 |
| LSTM/GRU/RNN | 10 |
| SVM | 8 |
| ANN/MLP | 8 |
| CNN | 7 |
| Ensemble | 6 |
| Logistic Regression | 5 |
| XGBoost/GBM | 5 |
| LLM | 4 |
| Naive Bayes | 3 |
| Decision Tree | 3 |
| KNN | 2 |
| Continual learning | 2 |
| Federated learning | 1 |
| Graph/GNN | 1 |

## Main observations (supported by the extracted fields above, not by claims from the full texts)
1. Classical TF-IDF + linear/tree models and BERT-family transformers dominate SMS/e-mail/URL detection; this matches ThreatX's Model A/B plan.
2. Phishing e-mail/URL studies are most numerous; Bangla-language *SMS scam* detection with real MFS data is hardly represented → ThreatX's niche.
3. Only 2 paper(s) touch continual learning / drift → the controlled retraining loop is under-studied for scams.
4. Reported accuracies in abstracts are mostly on public English datasets and are **not comparable** to ThreatX's synthetic-data results.
