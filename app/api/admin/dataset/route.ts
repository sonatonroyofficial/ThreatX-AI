import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { COOKIE, verifyToken } from "@/lib/adminAuth";
import { audit, trainingCandidates } from "@/lib/server/repo";

export const runtime = "nodejs";
/** Verified, PII-masked training candidates only. Retraining is a controlled, offline, human-triggered batch (ml/retrain.py). */
export async function GET() {
  if (!(await verifyToken((await cookies()).get(COOKIE)?.value))) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  try {
    const items = await trainingCandidates(); await audit(process.env.ADMIN_EMAIL || "admin", "export_candidates", "reports", { n: items.length });
    return NextResponse.json({ count: items.length, items }, { headers: { "Cache-Control": "no-store" } });
  } catch { return NextResponse.json({ error: "Database unavailable" }, { status: 503 }); }
}
