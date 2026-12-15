import { createHash } from "crypto";
import { toAsciiDigits } from "./pii";

/* Phase 8: scam-campaign intelligence. Entities are normalised and hashed; reports sharing an entity
   or a near-identical template are grouped. Grouping is SIMILARITY EVIDENCE only - it never accuses a person or business. */
const sha = (s: string) => createHash("sha256").update(s).digest("hex").slice(0, 16);

export function entitiesOf(text: string) {
  const t = toAsciiDigits(text);
  const urls = Array.from(t.match(/\b(?:https?:\/\/|www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|xyz|top|click|live|icu|info|co|bd|link|site|online|buzz|tk|ly)\b(?:\/\S*)?/gi) ?? []);
  const domains = Array.from(new Set(urls.map((u) => u.toLowerCase().replace(/^https?:\/\//, "").replace(/^www\./, "").split(/[/?#]/)[0])));
  const phones = Array.from(new Set((t.match(/(?:\+?88)?01[3-9]\d{8}\b/g) ?? []).map((p) => p.replace(/^\+?88/, ""))));
  return { domains, phoneHashes: phones.map((p) => sha("ph:" + p)) };
}

/** Template signature: lowercase, digits/urls/amounts removed, sorted unique informative tokens. */
export function templateSignature(text: string) {
  const toks = toAsciiDigits(text).toLowerCase().replace(/https?:\/\/\S+|\b\S+\.(?:com|xyz|top|click|live|icu|ly)\S*/g, " ").replace(/\d+/g, " ")
    .match(/[\p{L}\u0980-\u09FF]{3,}/gu) ?? [];
  return Array.from(new Set(toks)).sort();
}
export function jaccard(a: string[], b: string[]) {
  const A = new Set(a), B = new Set(b); let i = 0; for (const x of A) if (B.has(x)) i++;
  return A.size + B.size === 0 ? 0 : i / (A.size + B.size - i);
}
/** Deterministic key: shared domain > shared phone > template hash. */
export function campaignKey(text: string) {
  const e = entitiesOf(text);
  if (e.domains[0]) return "dom:" + sha(e.domains[0]);
  if (e.phoneHashes[0]) return "ph:" + e.phoneHashes[0];
  return "tpl:" + sha(templateSignature(text).slice(0, 12).join("|"));
}
