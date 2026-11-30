// One endpoint for the whole game. A "room" holds two players: A (who opened the site) and B (who gets a link).
// Each player has a secret key kept only on their own device. Every request must carry it, and the server
// only returns that player's own form and questions. The other player's status (done / not done) is shared.
import crypto from "node:crypto";
import { redis, TTL, newCode, send, validCode } from "./_lib/store.js";
import { askJSON, AIError, QUESTIONS_SCHEMA, SUMMARY_SCHEMA, questionsPrompt, summaryPrompt } from "./_lib/ai.js";
import { TOPICS } from "./_lib/topics.js";

const ROOMS_PER_IP_PER_DAY = 30;
const KITS_PER_IP_PER_DAY = 10;
const STATUS_IDS = ["good", "some", "serious"];
const STAGES = ["hub", "form", "wait-info", "answer", "wait-ans", "results"];

const tok = () => crypto.randomBytes(18).toString("base64url");
const same = (a, b) =>
  typeof a === "string" && typeof b === "string" && a.length === b.length &&
  crypto.timingSafeEqual(Buffer.from(a), Buffer.from(b));
const clip = (s, n) => String(s ?? "").trim().slice(0, n);
const other = (r) => (r === "a" ? "b" : "a");

async function overLimit(req, kind, max) {
  const ip = String(req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  const k = `rl:${kind}:${ip}:${new Date().toISOString().slice(0, 10)}`;
  const n = await redis.incr(k);
  if (n === 1) await redis.expire(k, 60 * 60 * 26);
  return n > max;
}

function cleanForm(f) {
  f = f || {};
  return {
    status: STATUS_IDS.includes(f.status) ? f.status : "",
    purpose: clip(f.purpose, 300),
    help: clip(f.help, 300),
    story: clip(f.story, 1500),
  };
}

function cleanPicks(picks, n) {
  if (!Array.isArray(picks) || picks.length !== n) return null;
  const out = [];
  for (const p of picks) {
    if (!p || (p.c !== "A" && p.c !== "B")) return null;
    const r = Array.isArray(p.r) ? [...new Set(p.r.filter((j) => j === 0 || j === 1))] : [];
    out.push({ c: p.c, r, other: clip(p.other, 120) });
  }
  return out;
}

const K = (code) => ({
  room: `room:${code}`, claimed: `claimed:${code}`, game: `game:${code}`, kitlock: `kitlock:${code}`,
  info: (r) => `info:${code}:${r}`, seen: (r) => `seen:${code}:${r}`, ans: (r) => `ans:${code}:${r}`, sum: `sum:${code}`, sumlock: `sumlock:${code}`,
});

async function makeSummary(k, room, game) {
  const [ia, ib, aa, ab] = await redis.mget(k.info("a"), k.info("b"), k.ans("a"), k.ans("b"));
  if (!aa || !ab) return null;
  if (!(await redis.set(k.sumlock, 1, { nx: true, ex: 600 }))) return null;
  try {
    const summary = await askJSON(summaryPrompt(room, game, aa, ab, ia, ib), SUMMARY_SCHEMA);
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
    // TODO payment: not decided yet whether A pays here (before the link) or at "kit" (the step 3 button).
    const room = {
      topic: TOPICS[body.topic] ? body.topic : "love",
      names: { a: nameA, b: nameB },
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

  // B opens the link for the first time: the link's one-time token is swapped for B's own key.
  if (action === "claim") {
    if (!same(body.claim, room.claim)) return send(res, 403, { error: "used" });
    if (!(await redis.set(k.claimed, 1, { nx: true, ex: TTL }))) return send(res, 409, { error: "used" });
    room.keyB = tok();
    await redis.set(k.room, room, { keepTtl: true });
    return send(res, 200, { key: room.keyB });
  }

  const role = same(body.key, room.keyA) ? "a" : room.keyB && same(body.key, room.keyB) ? "b" : null;
  if (!role) return send(res, 403, { error: "key" });

  if (action === "status") {
    // Presence: what each player is doing right now (filling in, answering n of 8), so the other sees it live.
    if (STAGES.includes(body.stage)) {
      await redis.set(k.seen(role), { stage: body.stage, n: Math.max(0, Math.min(20, Number(body.n) || 0)), at: Date.now() }, { ex: 60 });
    }
    const [ia, ib, game, aa, ab, sum, kitlock, sa, sb] = await redis.mget(
      k.info("a"), k.info("b"), k.game, k.ans("a"), k.ans("b"), k.sum, k.kitlock, k.seen("a"), k.seen("b"));
    const on = (x) => (x && Date.now() - x.at < 15000 ? { stage: x.stage, n: x.n } : {});
    const both = !!(aa && ab);
    return send(res, 200, {
      role, topic: room.topic, names: room.names, claimed: !!room.keyB,
      info: { a: !!ia, b: !!ib },
      kit: !!game, kitBusy: !game && !!kitlock,
      done: { a: !!aa, b: !!ab },
      mine: game ? null : (role === "a" ? ia : ib) || null, // own form only, for editing before the kit
      game: game ? { title: game.title, questions: game.questions } : null,
      answers: both ? { a: aa, b: ab } : null,
      summary: both ? sum || null : null,
      live: { a: on(sa), b: on(sb) },
    });
  }

  // A makes a fresh link for B (only while B has not filled in yet), e.g. if the old one was opened by someone else.
  if (action === "relink") {
    if (role !== "a") return send(res, 403, { error: "only_a" });
    if (await redis.get(k.info("b"))) return send(res, 409, { error: "b_done" });
    room.keyB = null;
    room.claim = tok();
    await redis.set(k.room, room, { keepTtl: true });
    await redis.del(k.claimed);
    return send(res, 200, { claim: room.claim });
  }

  if (action === "info") {
    if (await redis.get(k.game)) return send(res, 409, { error: "locked" });
    const f = cleanForm(body.form);
    if (!f.status || !(f.purpose || f.help || f.story) || !body.consent) return send(res, 400, { error: "missing" });
    await redis.set(k.info(role), f, { ex: TTL });
    return send(res, 200, { ok: true });
  }

  // Step 3 button ("รับคำถามสำหรับคุณสองคน"): either player can press it once both have filled in; only one set is made.
  if (action === "kit") {
    if (!process.env.ANTHROPIC_API_KEY) return send(res, 503, { error: "not_ready" });
    const existing = await redis.get(k.game);
    if (existing) return send(res, 200, { ok: true });
    const [ia, ib] = await redis.mget(k.info("a"), k.info("b"));
    if (!ia || !ib) return send(res, 409, { error: "need_info" });
    if (!(await redis.set(k.kitlock, 1, { nx: true, ex: 300 }))) return send(res, 202, { pending: true });
    if (await overLimit(req, "kit", KITS_PER_IP_PER_DAY)) {
      await redis.del(k.kitlock);
      return send(res, 429, { error: "limit" });
    }
    let out;
    try {
      out = await askJSON(questionsPrompt(room, ia, ib), QUESTIONS_SCHEMA);
    } catch (e) {
      await redis.del(k.kitlock);
      const c = e instanceof AIError ? e.code : "upstream";
      console.error("kit failed", c, e.message);
      return send(res, c === "busy" ? 429 : 502, { error: c });
    }
    const questions = (out.questions || [])
      .filter((q) => q && q.q && q.a && q.b)
      .slice(0, 8)
      .map((q) => ({ q: q.q, a: q.a, b: q.b, ra: (q.ra || []).slice(0, 2), rb: (q.rb || []).slice(0, 2) }));
    if (questions.length < 4) {
      await redis.del(k.kitlock);
      return send(res, 502, { error: "upstream" });
    }
    await redis.set(k.game, { title: clip(out.title || "8BIT สนิทใจ", 80), questions, createdAt: Date.now() }, { ex: TTL });
    await redis.del(k.kitlock);
    return send(res, 200, { ok: true });
  }

  if (action === "answer") {
    const game = await redis.get(k.game);
    if (!game) return send(res, 409, { error: "no_kit" });
    const picks = cleanPicks(body.picks, game.questions.length);
    if (!picks) return send(res, 400, { error: "bad_picks" });
    if (!(await redis.set(k.ans(role), picks, { nx: true, ex: TTL }))) return send(res, 409, { error: "already_answered" });
    let summary = null;
    if (await redis.get(k.ans(other(role)))) {
      if (process.env.ANTHROPIC_API_KEY) summary = await makeSummary(k, room, game).catch(() => null);
    }
    return send(res, 200, { ok: true, summary });
  }

  if (action === "summary") {
    const [game, existing] = await redis.mget(k.game, k.sum);
    if (existing) return send(res, 200, { summary: existing });
    if (!game) return send(res, 409, { error: "no_kit" });
    if (!process.env.ANTHROPIC_API_KEY) return send(res, 503, { error: "not_ready" });
    try {
      const summary = await makeSummary(k, room, game);
      return summary ? send(res, 200, { summary }) : send(res, 202, { pending: true });
    } catch (e) {
      return send(res, 502, { error: e.code || "upstream" });
    }
  }

  send(res, 400, { error: "action" });
}
