import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { COOKIE, verifyToken } from "@/lib/adminAuth";
import { audit, labelReport, listReports, setReportStatus, type ReportStatus } from "@/lib/server/repo";

const CATS = ["otp_pin_harvesting", "phishing", "financial_scam", "impersonation", "job_scam", "investment_scam", "ecommerce_scam", "suspicious_other", "legitimate"];

export const runtime = "nodejs";
const deny = () => NextResponse.json({ error: "Unauthorized" }, { status: 401 });
const authed = async () => verifyToken((await cookies()).get(COOKIE)?.value);

export async function GET() {
  if (!(await authed())) return deny();
  try { return NextResponse.json({ items: await listReports() }, { headers: { "Cache-Control": "no-store" } }); }
  catch { return NextResponse.json({ items: [], unavailable: true }); }
}

export async function PATCH(req: Request) {
  if (!(await authed())) return deny();
  const b = await req.json().catch(() => null);
  const actor = process.env.ADMIN_EMAIL || "admin";
  if (typeof b?.id !== "string") return NextResponse.json({ error: "Bad request" }, { status: 400 });
  try {
    if (typeof b.label === "string") {   // moderator labels a report for the trusted candidate set
      if (!CATS.includes(b.label) || !["en", "bn", "banglish"].includes(b.language)) return NextResponse.json({ error: "Bad label" }, { status: 400 });
      const ok = await labelReport(b.id, b.label, b.language, actor); await audit(actor, "label_report", b.id, { label: b.label });
      return ok ? NextResponse.json({ ok: true }) : NextResponse.json({ error: "Not found" }, { status: 404 });
    }
    if (!["pending", "approved", "rejected", "more-info"].includes(b?.status)) return NextResponse.json({ error: "Bad request" }, { status: 400 });
    const ok = await setReportStatus(b.id, b.status as ReportStatus); await audit(actor, "set_status", b.id, { status: b.status });
    return ok ? NextResponse.json({ ok: true }) : NextResponse.json({ error: "Not found" }, { status: 404 });
  }
  catch { return NextResponse.json({ error: "Database unavailable" }, { status: 503 }); }
}
