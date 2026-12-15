import { createHash } from "crypto";
import { getDb } from "@/lib/mongodb";
import type { ScanResult, RiskLevel } from "@/types";
import { entitiesOf } from "./campaigns";
import { maskPii, toAsciiDigits } from "./pii";

/* Community phone-number reports.
   Anti-prank design: a number is shown in other people's checks only after N INDEPENDENT reporters flagged it.
   One person (same network OR same device) can report a given number once, and only a few numbers per day.
   Public output is always worded as "reported by N people (unverified)" - never as a confirmed scam. */
export const PHONE_ALERT_THRESHOLD = Math.max(2, Number(process.env.PHONE_ALERT_THRESHOLD) || 3);
const DAILY_CAP = 10;
export const NUMBER_CATEGORIES = ["Phishing / OTP theft", "Fake prize or offer", "Impersonation", "Job or investment scam", "Harassment / threats", "Other"] as const;

const SALT = process.env.REPORTER_SALT || "threatx-reporter-v1";
const rh = (s: string) => createHash("sha256").update(SALT + s).digest("hex").slice(0, 24);

/** Accepts 01XXXXXXXXX, +8801XXXXXXXXX, 8801XXXXXXXXX (also Bangla digits, spaces and dashes). */
export function normalizeBdNumber(raw: string): string | null {
  const t = toAsciiDigits(raw).replace(/[\s\-().]/g, "");
  return t.match(/^(?:\+?88)?(01[3-9]\d{8})$/)?.[1] ?? null;
}
export const maskNumber = (n: string) => `${n.slice(0, 3)}******${n.slice(-2)}`;
const phoneHash = (n: string) => entitiesOf(n).phoneHashes[0];

let indexed = false;
async function col() {
  const d = await getDb();
  const c = d.collection("number_reports");
  if (!indexed) { indexed = true; Promise.all([c.createIndex({ phone_hash: 1, status: 1 }), c.createIndex({ ip_hash: 1, created_at: -1 })]).catch(() => { indexed = false; }); }
  return c;
}

export type RecordResult = { ok: true; reports: number; threshold: number; visible: boolean } | { ok: false; reason: "duplicate" | "limit" };

export async function recordNumberReport(a: { number: string; category: string; reason: string; ip: string; device?: string }): Promise<RecordResult> {
  const c = await col();
  const hash = phoneHash(a.number), ip_hash = rh("ip:" + a.ip);
  const device_hash = a.device && /^[\w-]{8,64}$/.test(a.device) ? rh("dev:" + a.device) : null;
  const same = [{ ip_hash }, ...(device_hash ? [{ device_hash }] : [])];
  if (await c.findOne({ phone_hash: hash, status: "active", $or: same })) return { ok: false, reason: "duplicate" };
  if ((await c.countDocuments({ ip_hash, created_at: { $gte: new Date(Date.now() - 864e5) } })) >= DAILY_CAP) return { ok: false, reason: "limit" };
  await c.insertOne({
    phone_hash: hash, masked: maskNumber(a.number), category: (NUMBER_CATEGORIES as readonly string[]).includes(a.category) ? a.category : "Other",
    reason: maskPii(a.reason).slice(0, 200), ip_hash, device_hash, status: "active", created_at: new Date(),
  });
  const reports = await c.countDocuments({ phone_hash: hash, status: "active" });
  return { ok: true, reports, threshold: PHONE_ALERT_THRESHOLD, visible: reports >= PHONE_ALERT_THRESHOLD };
}

export interface ReportedNumber { number: string; reports: number; categories: Record<string, number>; reasons: string[]; last: string }

/** Only numbers that reached the threshold are returned. */
export async function lookupNumbers(hashes: string[]): Promise<ReportedNumber[]> {
  if (!hashes.length) return [];
  const c = await col();
  const rows = await c.aggregate([
    { $match: { phone_hash: { $in: hashes }, status: "active" } }, { $sort: { created_at: -1 } },
    { $group: { _id: "$phone_hash", n: { $sum: 1 }, masked: { $first: "$masked" }, cats: { $push: "$category" }, reasons: { $push: "$reason" }, last: { $max: "$created_at" } } },
    { $match: { n: { $gte: PHONE_ALERT_THRESHOLD } } },
  ]).toArray();
  return rows.map((r) => {
    const categories: Record<string, number> = {};
    for (const k of r.cats as string[]) categories[k] = (categories[k] ?? 0) + 1;
    const reasons = Array.from(new Set((r.reasons as string[]).map((x) => x.trim()).filter((x) => x.length >= 4))).slice(0, 3);
    return { number: r.masked as string, reports: r.n as number, categories, reasons, last: (r.last as Date).toISOString() };
  });
}

const RANK: Record<RiskLevel, number> = { none: 0, verify: 1, suspicious: 2, high: 3 };
const NAMES = ["none", "verify", "suspicious", "high"] as const;

/** Adds community evidence to a scan result. Never throws (database trouble must not break scanning). */
export async function attachCommunity(result: ScanResult, text: string) {
  try {
    const found = await lookupNumbers(entitiesOf(text).phoneHashes);
    if (!found.length) return;
    result.community = { threshold: PHONE_ALERT_THRESHOLD, numbers: found };
    const top = Math.max(...found.map((f) => f.reports));
    for (const f of found) {
      result.indicators.push({
        name: { en: "Number reported by the community", bn: "নম্বরটি কমিউনিটি রিপোর্ট করেছে" },
        reason: { en: `${f.reports} separate people reported this number. This is an unverified community signal, not proof.`, bn: `${f.reports} জন আলাদা ব্যক্তি এই নম্বরটি রিপোর্ট করেছেন। এটি যাচাই-না-করা কমিউনিটি সংকেত, প্রমাণ নয়।` },
        evidence: f.number, source: "community", weight: Math.min(35, 10 + f.reports * 4),
      });
    }
    const target = NAMES[top >= PHONE_ALERT_THRESHOLD + 2 ? 2 : 1];
    if (RANK[target] > RANK[result.risk_level]) {
      if (result.risk_level === "none") result.summary = { en: "No other threat signals were found, but a phone number in this text has been reported by several people. Be careful and verify it independently.", bn: "অন্য কোনো ঝুঁকির সংকেত পাওয়া যায়নি, তবে এই লেখার একটি ফোন নম্বর কয়েকজন রিপোর্ট করেছেন। সতর্ক থাকুন এবং আলাদাভাবে যাচাই করুন।" };
      result.risk_level = target;
    }
  } catch (e) { console.error("[community] lookup failed", (e as Error).message); }
}

/* ---- admin moderation of number reports ---- */
export async function adminListNumbers() {
  const c = await col();
  const rows = await c.aggregate([
    { $sort: { created_at: -1 } },
    { $group: { _id: "$phone_hash", masked: { $first: "$masked" }, last: { $max: "$created_at" }, active: { $sum: { $cond: [{ $eq: ["$status", "active"] }, 1, 0] } }, rejected: { $sum: { $cond: [{ $eq: ["$status", "rejected"] }, 1, 0] } },
      entries: { $push: { id: { $toString: "$_id" }, category: "$category", reason: "$reason", status: "$status", at: "$created_at" } } } },
    { $sort: { last: -1 } }, { $limit: 100 },
  ]).toArray();
  return rows.map((r) => ({ phone: r._id as string, number: r.masked as string, active: r.active as number, rejected: r.rejected as number, visible: (r.active as number) >= PHONE_ALERT_THRESHOLD, threshold: PHONE_ALERT_THRESHOLD, last: (r.last as Date).toISOString(),
    entries: (r.entries as { id: string; category: string; reason: string; status: string; at: Date }[]).map((e) => ({ ...e, at: e.at.toISOString() })) }));
}

/** Reject/restore one report entry (by id) or every entry of a number (by phone hash). */
export async function setNumberReportStatus(target: { id?: string; phone?: string }, status: "active" | "rejected") {
  const c = await col();
  const { ObjectId } = await import("mongodb");
  const filter = target.id ? (ObjectId.isValid(target.id) ? { _id: new ObjectId(target.id) } : null) : target.phone && /^[a-f0-9]{16}$/.test(target.phone) ? { phone_hash: target.phone } : null;
  if (!filter) return 0;
  return (await c.updateMany(filter, { $set: { status } })).matchedCount;
}
