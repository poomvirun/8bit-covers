import { redis, TTL, newCode, send } from "./_lib/store.js";
import { askJSON, AIError, QUESTIONS_SCHEMA, questionsPrompt } from "./_lib/ai.js";
import { TOPICS } from "./_lib/topics.js";

const DAILY_LIMIT_PER_IP = 10;

export default async function handler(req, res) {
  if (req.method !== "POST") return send(res, 405, { error: "method" });
  if (!redis || !process.env.ANTHROPIC_API_KEY) return send(res, 503, { error: "not_ready" });
  const body = req.body || {};
  if (process.env.PLAY_PASS && body.pass !== process.env.PLAY_PASS) return send(res, 401, { error: "need_pass" });
  const f = body.form || {};
  const topic = TOPICS[body.topic] ? body.topic : "love";
  if (!f.me || !f.you || !(f.purpose || f.help || f.story) || !body.consent) return send(res, 400, { error: "missing" });

  const ip = String(req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  const day = new Date().toISOString().slice(0, 10);
  const rl = `rl:${ip}:${day}`;
  const n = await redis.incr(rl);
  if (n === 1) await redis.expire(rl, 60 * 60 * 26);
  if (n > DAILY_LIMIT_PER_IP) return send(res, 429, { error: "limit" });

  let out;
  try {
    out = await askJSON(questionsPrompt(f, topic), QUESTIONS_SCHEMA);
  } catch (e) {
    const code = e instanceof AIError ? e.code : "upstream";
    console.error("create failed", code, e.message);
    return send(res, code === "busy" ? 429 : 502, { error: code });
  }
  const questions = (out.questions || [])
    .filter((q) => q && q.q && q.a && q.b)
    .slice(0, 8)
    .map((q) => ({ q: q.q, a: q.a, b: q.b, ra: (q.ra || []).slice(0, 2), rb: (q.rb || []).slice(0, 2) }));
  if (questions.length < 4) return send(res, 502, { error: "upstream" });

  // Only the generated questions and first names are stored. The form answers are not kept.
  const game = {
    topic,
    title: String(out.title || "8BIT คิดยังไง?"),
    p1name: String(f.me).slice(0, 40),
    p2name: String(f.you).slice(0, 40),
    questions,
    createdAt: Date.now(),
  };
  let code;
  for (let i = 0; i < 5; i++) {
    code = newCode();
    if (await redis.set(`game:${code}`, game, { nx: true, ex: TTL })) break;
    code = null;
  }
  if (!code) return send(res, 500, { error: "store" });
  send(res, 200, { code, game });
}
