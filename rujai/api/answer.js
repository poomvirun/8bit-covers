import { redis, TTL, send, validCode } from "./_lib/store.js";
import { askJSON, SUMMARY_SCHEMA, summaryPrompt } from "./_lib/ai.js";

function cleanPicks(picks, n) {
  if (!Array.isArray(picks) || picks.length !== n) return null;
  const out = [];
  for (const p of picks) {
    if (!p || (p.c !== "A" && p.c !== "B")) return null;
    const r = Array.isArray(p.r) ? [...new Set(p.r.filter((j) => j === 0 || j === 1))] : [];
    out.push({ c: p.c, r, other: String(p.other || "").slice(0, 120) });
  }
  return out;
}

export default async function handler(req, res) {
  if (req.method !== "POST") return send(res, 405, { error: "method" });
  if (!redis) return send(res, 503, { error: "not_ready" });
  const { code: raw, role, picks } = req.body || {};
  const code = String(raw || "").toUpperCase();
  if (!validCode(code) || (role !== "p1" && role !== "p2")) return send(res, 400, { error: "bad" });
  const game = await redis.get(`game:${code}`);
  if (!game) return send(res, 404, { error: "not_found" });
  const clean = cleanPicks(picks, game.questions.length);
  if (!clean) return send(res, 400, { error: "bad_picks" });

  const ok = await redis.set(`ans:${code}:${role}`, clean, { nx: true, ex: TTL });
  if (!ok) return send(res, 409, { error: "already_answered" });

  const [a1, a2] = await redis.mget(`ans:${code}:p1`, `ans:${code}:p2`);
  let summary = null;
  if (a1 && a2 && (await redis.set(`sumlock:${code}`, 1, { nx: true, ex: 600 }))) {
    try {
      summary = await askJSON(summaryPrompt(game, a1, a2), SUMMARY_SCHEMA);
      await redis.set(`sum:${code}`, summary, { ex: TTL });
    } catch (e) {
      console.error("summary failed", e.code, e.message);
      await redis.del(`sumlock:${code}`);
    }
  }
  send(res, 200, { ok: true, both: !!(a1 && a2), summary });
}
