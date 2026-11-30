// The 10-question couple form. Ids must match FORM in public/index.html.
// kind: one = pick one, two = pick exactly two, text = optional short text.
const DAY = { home: "นอนอยู่บ้านด้วยกัน", cafe: "ไปคาเฟ่ เดินเล่น", trip: "ทริปต่างจังหวัด", apart: "ต่างคนต่างพักแล้วค่อยเจอ" };

export const FORM = [
  { id: "len", kind: "one", ask: "คบกันมานานแค่ไหน", opts: { talk: "ยังคุยๆ", lt1: "ไม่ถึงปี", y13: "1-3 ปี", y3: "3 ปีขึ้นไป" } },
  { id: "now", kind: "one", ask: "ตอนนี้เราสองคนเป็นแบบไหน", opts: { close: "ตัวติดกันตลอด", busy: "ต่างคนต่างยุ่งแต่ยังหวาน", far: "อยู่ไกลกัน", plan: "กำลังวางแผนอนาคต" } },
  { id: "dayMe", kind: "one", ask: "วันหยุดในฝันของตัวเอง", opts: DAY },
  { id: "sulk", kind: "one", ask: "เวลางอน อยากให้แฟนทำอะไร", opts: { now: "มาง้อทันที", space: "ให้เวลาเงียบๆ ก่อน", food: "ซื้อของกินมาง้อ", ask: "ถามตรงๆ ว่าเป็นอะไร" } },
  { id: "tired", kind: "one", ask: "เวลาเหนื่อย อยากได้อะไรจากแฟน", opts: { hug: "กอดเฉยๆ", listen: "ฟังเราบ่น", eat: "พาไปกินของอร่อย", alone: "ขอพักคนเดียวสักแป๊บ" } },
  { id: "joy", kind: "two", ask: "อะไรทำให้ใจฟูที่สุด (2 อย่าง)", opts: { words: "คำพูดหวานๆ", touch: "กอด จับมือ", gift: "ของขวัญเล็กๆ", acts: "ทำอะไรให้", time: "มีเวลาให้กันเต็มที่" } },
  { id: "dayYou", kind: "one", ask: "เดาว่าวันหยุดในฝันของแฟนคือ", opts: DAY },
  { id: "more", kind: "one", ask: "เดาว่าแฟนอยากให้ตัวเองทำอะไรมากขึ้น", opts: { time: "มีเวลาให้", chat: "ตอบแชตไวขึ้น", trip: "พาไปเที่ยว", love: "บอกรักบ่อยขึ้น", calm: "ใจเย็นขึ้น" } },
  { id: "cute", kind: "text", max: 200, ask: "แฟนน่ารักที่สุดตอนไหน" },
  { id: "know", kind: "text", max: 500, ask: "อยากให้แฟนรู้อะไรเกี่ยวกับตัวเองสักเรื่อง" },
];

// Keep only known ids and options. Returns null if a required (tap) question is missing.
export function cleanForm(f) {
  f = f || {};
  const out = {};
  for (const q of FORM) {
    const v = f[q.id];
    if (q.kind === "one") {
      if (!Object.hasOwn(q.opts, v)) return null;
      out[q.id] = v;
    } else if (q.kind === "two") {
      const a = Array.isArray(v) ? [...new Set(v)].filter((x) => Object.hasOwn(q.opts, x)) : [];
      if (a.length !== 2) return null;
      out[q.id] = a;
    } else {
      out[q.id] = String(v ?? "").trim().slice(0, q.max);
    }
  }
  return out;
}

// Readable lines for the AI prompt.
export function formLines(f) {
  f = f || {};
  return FORM.map((q) => {
    const v = f[q.id];
    let t = "-";
    if (q.kind === "one") t = q.opts[v] || "-";
    else if (q.kind === "two") t = (Array.isArray(v) ? v : []).map((x) => q.opts[x]).filter(Boolean).join(", ") || "-";
    else t = String(v ?? "").replace(/\s+/g, " ").trim() || "-";
    return `- ${q.ask}: ${t}`;
  }).join("\n");
}
