/* Privacy: mask personal data in user-submitted reports BEFORE storage.
   Phone numbers / domains are converted into one-way hashes (see campaigns.ts) so recurring-entity
   matching still works without keeping the raw victim data. */
const BN_DIGITS = "০১২৩৪৫৬৭৮৯";
export const toAsciiDigits = (s: string) => s.replace(/[০-৯]/g, (d) => String(BN_DIGITS.indexOf(d)));

export function maskPii(input: string): string {
  let s = toAsciiDigits(input);
  s = s.replace(/[\w.+-]+@[\w-]+\.[\w.-]+/g, "[email]");
  s = s.replace(/\b(?:\d[ -]?){13,19}\b/g, "[card]");                         // card numbers
  s = s.replace(/\b\d{10}\b|\b\d{13}\b|\b\d{17}\b/g, (m) => (/^01[3-9]\d{8}$/.test(m) ? m : "[id]")); // NID-like
  s = s.replace(/((?:otp|pin|code|password|passcode)\D{0,12})(\d{4,8})/gi, "$1[code]");         // secrets a victim may paste
  s = s.replace(/(\+?88)?(01[3-9])(\d{6})(\d{2})/g, "$2******$4");                              // phone: keep operator prefix + last 2
  return s;
}
