# รู้ใจกันแค่ไหน? (rujai)

Personalised "2 ทางเลือก" game: one person describes the relationship, Claude writes 8 questions, both people answer separately, then both see a side-by-side comparison and an AI summary.

## Deploy (Vercel)

1. Import this repository in Vercel and set **Root Directory** to `rujai`.
2. Storage: add the Upstash Redis integration (Vercel Marketplace). It sets `KV_REST_API_URL` / `KV_REST_API_TOKEN` (or `UPSTASH_REDIS_REST_URL` / `UPSTASH_REDIS_REST_TOKEN`).
3. Environment variables:
   - `ANTHROPIC_API_KEY`: from console.anthropic.com
   - `PLAY_PASS` (optional): while testing, only people who know this pass can create games.
4. Deploy.

## What is stored

Only first names, the generated questions, both players' answers and the summary, each with a 30-day expiry. The free-text form answers are sent to Claude once and never stored.

## Limits

- 10 new games per IP per day (`api/create.js`).
- Each game uses two Claude calls (questions + summary).
