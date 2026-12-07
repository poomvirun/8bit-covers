// One endpoint for the whole game. A "room" holds two players: A (who opened the site) and B (who gets a link).
// Each player has a secret key kept only on their own device. Every request must carry it.
// Flow: A types both nicknames, answers the questions (bank.js, 15 per game), then shares the link → B answers on their own phone → once both are done, both read the summary written by Claude.
import crypto from "node:crypto";
import { redis, TTL, newCode, send, validCode } from "./_lib/store.js";
import { askJSON, SUMMARY_SCHEMA, summaryPrompt, cleanSummary } from "./_lib/ai.js";
import { pickSet, qById, CATEGORIES } from "./_lib/bank.js";

const ROOMS_PER_IP_PER_DAY = 30;
const STAGES = ["hub", "form", "wait", "results"];

const tok = () => crypto.randomBytes(18).toString("base64url");
const same = (a, b) =>
  typeof a === "string" && typeof b === "string" && a.length === b.length &&
  crypto.timingSafeEqual(Buffer.from(a), Buffer.from(b));
const clip = (s, n) => String(s ?? "").trim().slice(0, n);

async function overLimit(req, kind, max) {
  const ip = String(req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  const k = `rl:${kind}:${ip}:${new Date().toISOString().slice(0, 10)}`;
  const n = await redis.incr(k);
  if (n === 1) await redis.expire(k, 60 * 60 * 26);
  return n > max;
}

// The couple's 20 questions, as the page shows them.
const questionsOf = (room) => room.qs.map((id) => {
  const q = qById(id);
  return { id, type: q.type, cat: q.category, catName: CATEGORIES[q.category], q: q.q, opts: q.opts || null, placeholder: q.placeholder || "", max: q.max || 300 };
});
// Rooms made before the v2 question bank can't be played any more.
const isOld = (room) => !Array.isArray(room.qs) || room.qs.some((id) => !qById(id));

// Keep only answers to this room's questions. All 20 are required.
// Choice: an option index, or {other: "typed text"}. Written: text.
function cleanAnswers(room, body) {
  const a = (body && body.a) || {};
  const out = { a: {}, hide: [] };
  for (const id of room.qs) {
    const q = qById(id), v = a[id];
    if (q.type === "choice") {
      if (Number.isInteger(v) && v >= 0 && v < q.opts.length) out.a[id] = v;
      else if (v && typeof v === "object" && clip(v.other, 120)) out.a[id] = { other: clip(v.other, 120) };
      else return null;
    } else {
      const t = clip(v, q.max);
      if (!t) return null;
      out.a[id] = t;
    }
  }
  const hide = Array.isArray(body && body.hide) ? body.hide : [];
  out.hide = room.qs.filter((id) => hide.includes(id));
  return out;
}

// What the partner may see of my answers: hidden ones are blanked.
const forPartner = (x) => ({ a: Object.fromEntries(Object.entries(x.a).map(([id, v]) => [id, x.hide.includes(id) ? null : v])), hide: x.hide });

const K = (code) => ({
  room: `room:${code}`, claimed: `claimed:${code}`,
  info: (r) => `info:${code}:${r}`, seen: (r) => `seen:${code}:${r}`, prog: (r) => `prog:${code}:${r}`, sum: `sum:${code}`, sumlock: `sumlock:${code}`,
});

async function makeSummary(k, room) {
  const [ia, ib] = await redis.mget(k.info("a"), k.info("b"));
  if (!ia || !ib) return null;
  if (!(await redis.set(k.sumlock, 1, { nx: true, ex: 600 }))) return null;
  try {
    // TODO payment: decide with Poom whether payment happens before the link or here (the only paid step).
    const summary = cleanSummary({ ...room, _hidden: [...ia.hide, ...ib.hide] }, await askJSON(summaryPrompt(room, ia, ib), SUMMARY_SCHEMA));
    await redis.set(k.sum, summary, { ex: TTL });
    return summary;
  } catch (e) {
    console.error("summary failed", e.code, e.message);
    await redis.del(k.sumlock);
    throw e;
  }
}

export default async function handler(req, res) {
  if (req.method !== "POST") return send(res, 405, { error: "method" });
  if (!redis) return send(res, 503, { error: "not_ready" });
  const body = req.body || {};
  const action = body.action;

  if (action === "create") {
    const nameA = clip(body.nameA, 40), nameB = clip(body.nameB, 40);
    if (!nameA || !nameB) return send(res, 400, { error: "missing" });
    if (process.env.PLAY_PASS && body.pass !== process.env.PLAY_PASS) return send(res, 401, { error: "need_pass" });
    if (await overLimit(req, "room", ROOMS_PER_IP_PER_DAY)) return send(res, 429, { error: "limit" });
    const room = {
      topic: "love", names: { a: nameA, b: nameB }, qs: pickSet(),
      keyA: tok(), keyB: null, claim: tok(), createdAt: Date.now(),
    };
    let code = null;
    for (let i = 0; i < 5 && !code; i++) {
      const c = newCode();
      if (await redis.set(`room:${c}`, room, { nx: true, ex: TTL })) code = c;
    }
    if (!code) return send(res, 500, { error: "store" });
    return send(res, 200, { code, key: room.keyA, claim: room.claim });
  }

  const code = String(body.code || "").toUpperCase();
  if (!validCode(code)) return send(res, 400, { error: "code" });
  const k = K(code);
  const room = await redis.get(k.room);
  if (!room) return send(res, 404, { error: "not_found" });
  if (isOld(room)) return send(res, 410, { error: "old" });

  // B opens the link for the first time: the link's one-time token is swapped for B's own key.
  if (action === "claim") {
    // The partner's link works every time it is opened (in-app browsers like LINE/IG often forget what they stored).
    // "สร้างลิงก์ใหม่" (relink) changes the claim, so an old link stops working.
    if (!same(body.claim, room.claim)) return send(res, 403, { error: "used" });
    if (room.keyB) return send(res, 200, { key: room.keyB });
    if (!(await redis.set(k.claimed, 1, { nx: true, ex: TTL }))) {
      const again = await redis.get(k.room); // two opens at the same moment: hand back the key the first one made
      return again && again.keyB ? send(res, 200, { key: again.keyB }) : send(res, 409, { error: "busy" });
    }
    room.keyB = tok();
    await redis.set(k.room, room, { keepTtl: true });
    return send(res, 200, { key: room.keyB });
  }

  const role = same(body.key, room.keyA) ? "a" : room.keyB && same(body.key, room.keyB) ? "b" : null;
  if (!role) return send(res, 403, { error: "key" });
  const other = role === "a" ? "b" : "a";

  if (action === "status") {
    if (STAGES.includes(body.stage)) await redis.set(k.seen(role), { stage: body.stage, at: Date.now() }, { ex: 60 });
    // how many questions I have answered so far (shown to my partner while they wait)
    const n = Number(body.n);
    if (Number.isInteger(n) && n >= 0 && n <= room.qs.length) await redis.set(k.prog(role), n, { ex: TTL });
    const [ia, ib, sum, sa, sb, pa, pb] = await redis.mget(k.info("a"), k.info("b"), k.sum, k.seen("a"), k.seen("b"), k.prog("a"), k.prog("b"));
    const cnt = (info, p) => (info ? room.qs.length : Number(p) || 0);
    const on = (x) => (x && Date.now() - x.at < 15000 ? { stage: x.stage } : {});
    const both = !!(ia && ib);
    const mine = role === "a" ? ia : ib, theirs = role === "a" ? ib : ia;
    return send(res, 200, {
      role, names: room.names, claimed: !!room.keyB,
      questions: questionsOf(room),
      info: { a: !!ia, b: !!ib },
      mine: mine || null,
      answers: both ? { [role]: mine, [other]: forPartner(theirs) } : null,
      summary: both ? sum || null : null,
      live: { a: on(sa), b: on(sb) },
      progress: { a: cnt(ia, pa), b: cnt(ib, pb), total: room.qs.length },
    });
  }

  // A player fixes their own nickname (B sees the name A typed and can correct it). Only before the summary exists.
  if (action === "rename") {
    const name = clip(body.name, 40);
    if (!name) return send(res, 400, { error: "missing" });
    if (await redis.get(k.sum)) return send(res, 409, { error: "locked" });
    room.names[role] = name;
    await redis.set(k.room, room, { keepTtl: true });
    return send(res, 200, { names: room.names });
  }

  // A makes a fresh link for B (only while B has not answered yet), e.g. if the old one was opened by someone else.
  if (action === "relink") {
    if (role !== "a") return send(res, 403, { error: "only_a" });
    if (await redis.get(k.info("b"))) return send(res, 409, { error: "b_done" });
    room.keyB = null;
    room.claim = tok();
    await redis.set(k.room, room, { keepTtl: true });
    await redis.del(k.claimed);
    return send(res, 200, { claim: room.claim });
  }

  // Save my answers. Editable until both have answered.
  if (action === "info") {
    const [mine, theirs] = await redis.mget(k.info(role), k.info(other));
    if (mine && theirs) return send(res, 409, { error: "locked" });
    const x = cleanAnswers(room, body);
    if (!x || !body.consent) return send(res, 400, { error: "missing" });
    await redis.set(k.info(role), x, { ex: TTL });
    const summary = null;
    // The summary is made when the results page asks for it (action "summary"), so saving stays fast.
    return send(res, 200, { ok: true, summary });
  }

  if (action === "summary") {
    const existing = await redis.get(k.sum);
    if (existing) return send(res, 200, { summary: existing });
    if (!process.env.ANTHROPIC_API_KEY) return send(res, 503, { error: "not_ready" });
    try {
      const summary = await makeSummary(k, room);
      return summary ? send(res, 200, { summary }) : send(res, 202, { pending: true });
    } catch (e) {
      return send(res, 502, { error: e.code || "upstream" });
    }
  }

  send(res, 400, { error: "action" });
}
