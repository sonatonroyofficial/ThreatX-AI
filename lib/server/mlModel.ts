import model from "./model_v1.json";

/* Independent ML evidence source (TF-IDF + logistic regression, exported from ml/train_eval.py).
   Pure TypeScript so no Python service is required. This is a research-prototype classifier trained on a
   synthetic seed dataset: treat its output as ONE piece of evidence, never as proof. */
type M = { analyzer: "word" | "char"; vocab: Record<string, number>; idf: number[]; coef: number[]; intercept: number; prob: boolean; version: string };
const m = model as unknown as M;

function ngrams(text: string): string[] {
  const t = text.toLowerCase();
  if (m.analyzer === "word") {
    const tok = t.match(/[\p{L}\p{N}_\u0980-\u09FF]+/gu) ?? [];
    const out = [...tok];
    for (let i = 0; i < tok.length - 1; i++) out.push(tok[i] + " " + tok[i + 1]);
    return out;
  }
  const out: string[] = [];
  for (const w0 of t.split(/\s+/).filter(Boolean)) {
    const w = " " + w0 + " ";
    for (let n = 2; n <= 5; n++) {
      let off = 0;
      while (off + n <= w.length) { out.push(w.slice(off, off + n)); off++; }
    }
  }
  return out;
}

export interface MlResult { score: number; fraud: boolean; top: string[]; version: string }

/** Returns P(fraud) (0..1) and the strongest contributing n-grams for explainability. */
export function mlScore(text: string): MlResult {
  const tf = new Map<number, number>();
  for (const g of ngrams(text)) { const i = m.vocab[g]; if (i !== undefined) tf.set(i, (tf.get(i) ?? 0) + 1); }
  let norm = 0; const w = new Map<number, number>();
  for (const [i, c] of tf) { const v = (1 + Math.log(c)) * m.idf[i]; w.set(i, v); norm += v * v; }
  norm = Math.sqrt(norm) || 1;
  let z = m.intercept; const contrib: [number, number][] = [];
  const inv = Object.keys(m.vocab).length > 0 ? null : null; void inv;
  for (const [i, v] of w) { const c = (v / norm) * m.coef[i]; z += c; contrib.push([i, c]); }
  const score = m.prob ? 1 / (1 + Math.exp(-z)) : z;
  const names = new Map(Object.entries(m.vocab).map(([k, v]) => [v, k]));
  const top = contrib.filter(([, c]) => c > 0).sort((a, b) => b[1] - a[1]).slice(0, 4).map(([i]) => names.get(i)!).filter(Boolean);
  return { score, fraud: score >= 0.5, top, version: m.version };
}
