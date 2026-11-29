import { redis, send, validCode } from "./_lib/store.js";

export default async function handler(req, res) {
  if (!redis) return send(res, 503, { error: "not_ready" });
  const code = String(req.query.code || "").toUpperCase();
  if (!validCode(code)) return send(res, 400, { error: "code" });
  const [game, a1, a2, summary] = await redis.mget(`game:${code}`, `ans:${code}:p1`, `ans:${code}:p2`, `sum:${code}`);
  if (!game) return send(res, 404, { error: "not_found" });
  const both = !!(a1 && a2);
  // Nobody sees the other person's answers until both have answered.
  send(res, 200, {
    game,
    done: { p1: !!a1, p2: !!a2 },
    answers: both ? { p1: a1, p2: a2 } : null,
    summary: both ? summary || null : null,
  });
}
