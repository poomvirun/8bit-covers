// Retry the summary if it failed the first time (called by the results page).
import { redis, TTL, send, validCode } from "./_lib/store.js";
import { askJSON, SUMMARY_SCHEMA, summaryPrompt } from "./_lib/ai.js";

export default async function handler(req, res) {
  if (req.method !== "POST") return send(res, 405, { error: "method" });
  if (!redis) return send(res, 503, { error: "not_ready" });
  const code = String((req.body || {}).code || "").toUpperCase();
  if (!validCode(code)) return send(res, 400, { error: "code" });
  const [game, a1, a2, existing] = await redis.mget(`game:${code}`, `ans:${code}:p1`, `ans:${code}:p2`, `sum:${code}`);
  if (!game || !a1 || !a2) return send(res, 404, { error: "not_ready" });
  if (existing) return send(res, 200, { summary: existing });
  if (!(await redis.set(`sumlock:${code}`, 1, { nx: true, ex: 600 }))) return send(res, 202, { pending: true });
  try {
    const summary = await askJSON(summaryPrompt(game, a1, a2), SUMMARY_SCHEMA);
    await redis.set(`sum:${code}`, summary, { ex: TTL });
    send(res, 200, { summary });
  } catch (e) {
    await redis.del(`sumlock:${code}`);
    send(res, 502, { error: e.code || "upstream" });
  }
}
