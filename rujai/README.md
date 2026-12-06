# 8Bitกระชับมิตร (rujai)

Couples game: player A opens the site and types both nicknames and sends B a one-time link. Both answer the same 20 questions (10 choice + 10 written, api/_lib/bank.js, each with analysis metadata) one at a time on their own device, and can tick "hide from partner" per question. Once both are done, the results page shows 6 chapters: 1-5 written by Claude from all answers + metadata (structured JSON, refs back to question ids, no scores), 6 = both players' stored answers in tabs/accordions (hidden ones blanked on the server).

## Deploy (Vercel)

1. Import this repository in Vercel and set **Root Directory** to `rujai`.
2. Storage: add the Upstash Redis integration (Vercel Marketplace). It sets `KV_REST_API_URL` / `KV_REST_API_TOKEN` (or `UPSTASH_REDIS_REST_URL` / `UPSTASH_REDIS_REST_TOKEN`).
3. Environment variables:
   - `ANTHROPIC_API_KEY`: from console.anthropic.com
   - `PLAY_PASS` (optional): while testing, only people who know this pass can create games.
4. Deploy.

## What is stored

Room (names, the couple's 20 question ids, two device keys), each player's answers and hidden list, and the summary, each with a 30-day expiry. Before both are done a player's answers are only returned to their own key; after that the partner gets them with hidden answers set to null.

## Limits

- 30 new rooms per IP per day (`api/room.js`).
- Each game uses one Claude call (the summary).

Storage: Upstash Redis connected in Vercel on 2026-11-30 (free plan). The summary still needs ANTHROPIC_API_KEY.
