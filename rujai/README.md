# 8Bitกระชับมิตร (rujai)

Couples game: player A opens the site and types both nicknames, which picks 20 questions for this couple from the bank in api/_lib/bank.js (18 tap from 10 categories + 2 optional typed). Each player answers the same 20 about themselves on their own device (B via a one-time link) and can tick "hide from partner" per question. Once both are done, both see the answers side by side (hidden ones blanked on the server) and a summary from Claude that never mentions hidden answers.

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
