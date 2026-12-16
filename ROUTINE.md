# Weekly routine (fully automatic)

A scheduled Claude session runs this every Monday. Tyler asked on 2026-11-01 for
the whole thing to run on its own with no approvals. **Do not ask anyone to
approve anything.** Finish the week, or skip it and leave a note. Never half-publish.

Work in a clone of this repo on `main`. Secrets come from the environment
(`MARKET_WP_USER`, `MARKET_WP_APP_PASSWORD`, `BUFFER_API_KEY`). Never print them.

1. `pip install -r requirements.txt`, then `python -m unittest discover -s tests`.
   If tests fail, stop and skip the week (step 8).
2. Work out the date: the coming Wednesday, or the holiday override in config.json (`python -m weekly pick` handles both by default, and `plan.json` records the date).
   If `weeks/<date>/out.json` already says `"status": "scheduled"`, the week is
   done, so stop. If it says `"draft"`, go straight to step 5.
3. `python -m weekly pick`. If it exits with "only N eligible beers", rerun once
   with `--theme new-arrivals`, then `--theme hidden-gems`. If that still fails, skip the week.
4. Write `weeks/<date>/copy.json`. Follow COPY_GUIDE.md exactly, and use only
   facts from `plan.json` (each beer's description excerpt, styles and price).
   Read `/mnt/project-files/research/na-beer-club-brief.md` for voice if it's available.
5. `python -m weekly draft --date <date>`. It validates and lints the copy (banned
   phrases, placeholders, lengths). On a lint error, fix the copy and rerun. Then
   open `weeks/<date>/<image>.png` and `preview.html` and check them yourself:
   correct beers, no broken images, nothing off-brand. Fix and rerun if needed.
6. `python -m weekly publish --date <date> --approved-by auto-routine`.
   This schedules the WordPress post for 10:00 ET on that date and the Buffer
   carousel for 12:00 ET. Mailchimp's RSS campaign emails the post on its own.
6b. Update Tyler's marketing dashboard (he dropped Google Calendar on 2026-11-03;
   never add calendar events). With the ArtifactData tool, `set` the document
   `<date>` in collection `market_weeks` on https://claude.ai/artifact/Nrawy3ZbqYyF6HMp35K9K6
   with `{"note": "<theme label>: <beer names>. Post: <link>. Buffer: <post ids>.",
   "noEmail": <true only if the email is skipped this week>}` (pass `if_version` if the
   document already exists). For a skipped week, set `{"skipped": true, "note": "<reason>"}`.
   If the tool is unavailable, note it in the summary; it never blocks publishing.
7. Commit `weeks/<date>/` and `state/featured.json` to `main` with the message
   "Weekly picks <date>: <theme label>" and push.
8. Skipping a week: delete nothing, publish nothing. Write `weeks/<date>/SKIPPED.md`
   with the reason and the exact error, commit, push.
9. Last, reply with a short summary: date, theme, beers, post link, Buffer post
   ids, whether the dashboard was updated (or why the week was skipped).
