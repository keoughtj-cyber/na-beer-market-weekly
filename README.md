# NA Beer Market weekly

Every week this publishes one "Weekly Picks" post on
[market.nabeerclub.com](https://market.nabeerclub.com), featuring 4 or 5 in-stock
non-alcoholic beers. It then schedules the same picks to Instagram and Facebook
through Buffer. Mailchimp's RSS-to-email campaign picks up the new post from the
category feed and sends the weekly email.

**It runs on its own.** Tyler asked (2026-11-01) for no approval step. Instead,
safety comes from automatic checks: tests, copy lint (banned phrases, placeholders,
lengths), stock and repeat rules, and pinned Buffer channels. Any failure skips the week
rather than publishing something half-made.

## The weekly loop

| When | What happens |
|---|---|
| Monday | A scheduled Claude session follows [ROUTINE.md](ROUTINE.md): `pick`, write `copy.json` per [COPY_GUIDE.md](COPY_GUIDE.md), `draft`, self-check, then `publish`. |
| Wednesday 10:00 ET | WordPress publishes the post. |
| Wednesday 11:00 ET | Mailchimp RSS emails the post. |
| Wednesday 12:00 ET | Buffer posts the carousel to Instagram and Facebook (orders peak around noon and 5pm ET). |
| Holiday weeks | `config.json → date_overrides` moves a week: Used for Thanksgiving 2026 (moved to Tuesday). Since 2026-12-16 every week goes out on Wednesday (Tyler); the Mailchimp RSS campaign must check Wednesdays. |
| Any check fails | Nothing is published, and `weeks/<date>/SKIPPED.md` records why. |

## Commands

```bash
pip install -r requirements.txt
python -m weekly pick [--date 2026-11-05] [--theme new-arrivals]   # writes weeks/<date>/plan.json
# write weeks/<date>/copy.json
python -m weekly draft   --date 2026-11-05 [--dry-run]              # WP draft + na-beer-market-weekly-picks-<date>.png + preview.html
python -m weekly publish --date 2026-11-05 --approved-by Tyler [--dry-run]
python -m weekly buffer-channels                                     # list Buffer channel ids
python -m weekly buffer-test --date 2026-11-05                       # save the week to Buffer as drafts only
python -m unittest discover -s tests
```

`--date` is the day the week goes live (normally Wednesday). `--dry-run` renders locally and never
writes to WordPress or Buffer.

## How beers are picked

- In stock, published, with a photo and at least `min_stock` (6) units.
- Not featured in the last `no_repeat_weeks` (6) weeks. History is kept in `state/featured.json`.
- At most `max_per_brand` (2) per brand.
- The theme rotates through `config.json → rotation`: new arrivals, hoppy, crisp,
  hidden gems, dark and malty, fruity and sour. Seasonal windows override the rotation
  (Thanksgiving, holiday party, Dry January).
- To keep a product out for good, use `always_exclude_product_ids` or `always_exclude_name_contains`.

## Secrets (cloud environment variables, never committed)

| Variable | What |
|---|---|
| `MARKET_WP_USER`, `MARKET_WP_APP_PASSWORD` | WordPress application password for the Market |
| `BUFFER_API_KEY` | Buffer personal API key (Buffer settings → API) |

The environment's network policy must allow `market.nabeerclub.com` and `api.buffer.com`.

## Files

- `weekly/`: the code (stdlib + Pillow).
- `weeks/<date>/`: `plan.json` (picked beers), `copy.json` (the words), the cover image plus one `-slide<N>.png` per beer (posted as an Instagram/Facebook carousel),
  `preview.html`, and `out.json` (WordPress/Buffer ids and status). Committed every week as a record.
- `state/featured.json`: which beers ran which week.
- `assets/logo-market.png`: NA Beer Market logo for the social image.

## Notes

- Channel ids are pinned in `config.json → buffer.channel_ids` because the Buffer org also holds an unrelated Instagram account.
- Buffer's GraphQL API is in public beta. If Instagram needs extra post fields, set
  them in `config.json → buffer.extra_input.instagram` without changing code.
- The Market host returns 406 to Python's default User-Agent, so `weekly/http.py`
  sends a curl-like one.

- `email/mailchimp-rss-template.html`: the HTML of the Mailchimp RSS campaign (house look: cream, red bar, Georgia). The email body is not the web post: `draft` saves a phone-first, table-based version as post meta `nabc_email_html` (preview in `weeks/<date>/email-preview.html`), and Market Code Snippet #36 serves that meta in the weekly-picks feed. The campaign "NA Beer Market - Weekly Picks (RSS)" (checks Wednesdays 11:00 ET (Tuesdays/Thursdays before 2026-12-16) and sends only when the feed has a new post).
