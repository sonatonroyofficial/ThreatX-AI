import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { COOKIE, verifyToken } from "@/lib/adminAuth";
import { audit } from "@/lib/server/repo";
import { adminListNumbers, setNumberReportStatus } from "@/lib/server/numbers";

export const runtime = "nodejs";
const deny = () => NextResponse.json({ error: "Unauthorized" }, { status: 401 });
const authed = async () => verifyToken((await cookies()).get(COOKIE)?.value);

export async function GET() {
  if (!(await authed())) return deny();
  try { return NextResponse.json({ items: await adminListNumbers() }, { headers: { "Cache-Control": "no-store" } }); }
  catch { return NextResponse.json({ items: [], unavailable: true }); }
}

/** PATCH { id | phone, status: "active" | "rejected" } - reject (remove from counts) or restore. */
export async function PATCH(req: Request) {
  if (!(await authed())) return deny();
  const b = await req.json().catch(() => null);
  if (!["active", "rejected"].includes(b?.status) || (typeof b?.id !== "string" && typeof b?.phone !== "string")) return NextResponse.json({ error: "Bad request" }, { status: 400 });
  try {
    const n = await setNumberReportStatus({ id: typeof b.id === "string" ? b.id : undefined, phone: typeof b.phone === "string" ? b.phone : undefined }, b.status);
    await audit(process.env.ADMIN_EMAIL || "admin", "number_report_" + b.status, String(b.id ?? b.phone), { matched: n });
    return n ? NextResponse.json({ ok: true, matched: n }) : NextResponse.json({ error: "Not found" }, { status: 404 });
  } catch { return NextResponse.json({ error: "Database unavailable" }, { status: 503 }); }
}
