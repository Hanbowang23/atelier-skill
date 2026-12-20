# Personal references

When the brief calls for personal taste, start with the work and comments the user names. If authorized and available, read `atelier-profile.json` from their private Library. Distinguish copies by `profileId`, revision and the source they specified. Skip the archive if asked. Say what you could access and leave gaps open.

## Retrieve evidence

Run this example from the skill directory.

```sh
python3 scripts/taste.py find ../../profile.json poster space --evidence
```

This groups feedback by choice and preserves sources, original comments and scope. It omits images and previous guesses. Omit the keyword to search related contexts. Use keywords to search across contexts. The search matches text literally after normalization.

- Add context aliases with `--alias`. Each group defaults to three records. Set `--limit 0` for all.
- Use `--grouped` for richer context or check permitted originals for visual detail.
- Before predicting, pass the target and its variants to `--exclude` as many times as needed. It follows IDs, family and project links, sources and paired identifiers. It also filters records marked `holdout`, `revoked` or `excluded`. Check unmarked relationships manually. Without isolation, describe the exercise as retrospective.

Look for counterexamples, context and recent corrections. Separate quotes from interpretations. Preserve ties, liking both and rejecting both as distinct choices. With insufficient evidence, abstain. Leave room for new directions.

## Keep profiles private

Write only on explicit request. Keep personal data out of the skill, public examples and third-party tools. An empty schema 1 profile looks like this.

```json
{"schema":1,"revision":0,"records":[]}
```

Each record needs a unique string `id`, `scene` (context), `title`, `choice`, `reason` (original comment), `hypothesis` (interpretation), `source` and `tags` (array of strings). Keep unknown reasons empty. Choices are `like`, `dislike`, `A`, `B`, `both`, `neither`, `neutral` or `project`. Preserve scope, original source, display order and extra fields. Use private identifiers for A and B in `pair`. Optional `image` and `imageB` hold PNG, JPEG or WebP data URL previews.

Read the latest revision before a conditional write. Deduplicate by ID, merge nonconflicting records and verify the saved copy. Keep both versions when uncertain. Missing entries alone do not prove deletion. Drop invalidated interpretations after corrections or deletions. Remove embedded previews along with a deleted record. Deleting external originals requires separate permission. Report any sync failure.

## Build a local studio

```sh
python3 scripts/taste.py build ../../profile.json ../../personal-studio.html
```

The editor needs complete records and a nonnegative integer revision. A source may be a string or a structured object. Objects are read-only in the form. Give each work a distinct source so unrelated records do not get excluded together.

Named pages merge records into the current identity. For a separate identity, build another page. If local data belongs to a different profile, download the original backup, check ownership and rebuild separately. Export edits made in read-only mode. If another window saved first, copy your unsaved input before reopening the latest profile. Export explicitly to move between devices. The generated HTML contains plaintext data.
