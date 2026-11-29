import { send, redis } from "./_lib/store.js";
export default function handler(req, res) {
  send(res, 200, {
    needPass: !!process.env.PLAY_PASS,
    ready: !!(redis && process.env.ANTHROPIC_API_KEY),
  });
}
