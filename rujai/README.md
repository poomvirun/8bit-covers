# 8Bitกระชับมิตร (rujai)

Personalised "2 ทางเลือก" game: player A opens the site and types both nicknames, each player fills in the same 10-question couple form (mostly taps, see api/_lib/form.js) on their own device (B via a one-time link), pressing step 3 has Claude write 8 cute questions from both forms, both answer separately, then both see a side-by-side comparison and a summary with ideas that suit both.

## Deploy (Vercel)

1. Import this repository in Vercel and set **Root Directory** to `rujai`.
2. Storage: add the Upstash Redis integration (Vercel Marketplace). It sets `KV_REST_API_URL` / `KV_REST_API_TOKEN` (or `UPSTASH_REDIS_REST_URL` / `UPSTASH_REDIS_REST_TOKEN`).
3. Environment variables:
   - `ANTHROPIC_API_KEY`: from console.anthropic.com
   - `PLAY_PASS` (optional): while testing, only people who know this pass can create games.
4. Deploy.

## What is stored

Room (names, topic, two device keys), each player's own form, the generated questions, both players' answers and the summary, each with a 30-day expiry. A player's form is only ever returned to that player's own key.

## Limits

- 30 new rooms and 10 question kits per IP per day (`api/room.js`).
- Each game uses two Claude calls (questions + summary).

Storage: Upstash Redis connected in Vercel on 2026-11-30 (free plan). Questions still need ANTHROPIC_API_KEY.
