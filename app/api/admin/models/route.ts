import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { readFile } from "fs/promises";
import path from "path";
import { COOKIE, verifyToken } from "@/lib/adminAuth";

export const runtime = "nodejs";
const rd = async (p: string) => { try { return JSON.parse(await readFile(path.join(process.cwd(), p), "utf8")); } catch { return null; } };

/** Read-only model/evaluation overview for the admin dashboard (model + dataset versions, comparison, registry/rollback state). */
export async function GET() {
  if (!(await verifyToken((await cookies()).get(COOKIE)?.value))) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const [results, hybrid, registry, model, fusion] = await Promise.all([rd("ml/results.json"), rd("ml/hybrid_results.json"), rd("ml/artifacts/registry.json"), rd("lib/server/model_v1.json"), rd("ml/fusion_params.json")]);
  const pick = (k: string) => results?.results?.[k]?.test;
  return NextResponse.json({
    production: model ? { version: model.version, kind: model.kind, features: Object.keys(model.vocab).length, trained_on: model.trained_on, note: model.note } : null,
    dataset: { version: "synthetic_seed_v1", rows: 1529, note: "Author-written synthetic seed; metrics are not real-world accuracy" },
    comparison: results ? [["A keyword (existing)", pick("A_keyword_existing")], ["B ML (selected)", pick(results.selected)]].map(([n, m]: any) => ({ name: n, f1: m?.f1, precision: m?.precision, recall: m?.recall, fpr: m?.fpr })) : [],
    hybrid: hybrid ?? null, fusion, registry: registry ?? { production: "v1", versions: {} },
  }, { headers: { "Cache-Control": "no-store" } });
}
