# Week 2026-12-17 skipped (RESOLVED 2026-12-16: published after Tyler fixed the Buffer secret; see out.json)

**Reason:** Buffer rejected the API key, so the Instagram and Facebook posts could not be scheduled. Per ROUTINE.md we never half-publish, so the WordPress post was put back to draft.

**Exact error** (from `python -m weekly publish --date 2026-12-17 --approved-by auto-routine`, run 2026-12-14):

```
weekly.http.HTTPError: HTTP 401 from https://api.buffer.com: {"errors":[{"message":"Access token is not valid","extensions":{"code":"UNAUTHENTICATED"}}]}
```

A read-only query (`{ account { organizations { id } } }`) returns the same 401, so the key itself is invalid or revoked, not this post.

**State left behind**
- WordPress post 42234 on market.nabeerclub.com: **draft** (it was briefly set to scheduled, then reverted). Media 42235+ (cover + 5 slides) uploaded with real product photos.
- Nothing sent to Buffer. Mailchimp RSS won't send (no new published post).
- `state/featured.json` unchanged.
- Copy, plan, images and preview are in this folder and passed lint + visual check.

**Also fixed this run:** product photos from `i0.wp.com` (Jetpack CDN) are blocked in the cloud environment, which made blank images. `plan.json` image URLs were rewritten to the origin `market.nabeerclub.com/wp-content/uploads/...` and the 6 blank media uploads (42228-42233) were deleted. Worth making `pick` do this by default.

**To publish:** add a fresh Buffer personal API key as `BUFFER_API_KEY` in the cloud environment, then run `python -m weekly publish --date 2026-12-17 --approved-by <name>` before Thursday 10:00 ET (remove the `skipped` field from out.json first if publish complains).
