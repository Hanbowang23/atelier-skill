# Compare designs

If you have descriptions alone, make a provisional concept choice and reserve visual judgment until you see the work. Assess creative potential, personal preference and delivery defects separately. Flag repairable problems without losing what works in the original.

Use [personal evidence](memory.md) on request. Consult authorized examples or expert notes when useful. Consider the original constraints and never invent sources or endorsements.

## Test an effect

Fix the conditions and measures in advance. Use unfamiliar briefs, the same model and comparable budgets. Useful comparisons include free creation versus guidance, general versus personal selection from the same work, and missed defects versus false alarms.

Balance positions within each model and subject. Isolate contexts, related work and answers. Record versions and the material actually read. State any limits. Save predictions before showing anonymous designs. Collect the viewer’s actual choices, allow skips and never fill in answers for them. Report defects, preference, time and rework separately. Keep steps optional when the evidence shows no reliable gain.

## Make an offline ballot

Install Pillow. Put two static PNG, JPEG or WebP files of equal pixel dimensions beside a manifest. Paths must stay within the manifest directory. Give each pair a unique ID and related pairs the same block. Include the same prediction methods on every row, with A, B or ? for abstention. Use an empty `calls` object for a comparison without predictions.

```json
{"items":[{"id":"01","block":"poster","A":"a.png","B":"b.png","calls":{"base":"A","personal":"?"}}]}
```

From the skill directory, choose an output folder that does not yet exist.

```sh
python3 scripts/ballot.py prepare ../../manifest.json ../../ballot
```

Keep `lock.json` private and record the printed digest before sharing. Present the pairs in the locked order in chat or share only `review.html`. Voting is enabled once both images decode. Retry a failed pair or move on. No answers are sent automatically.

## Score the response

Verify the digest, then replace ANSWER_CODE with the complete code from the viewer.

```sh
python3 scripts/ballot.py score ../../ballot/lock.json ANSWER_CODE
```

The code contains a digest, a period and one character per pair. L and R select the first or second image. T means tied, B means both, N means neither and a dash means unanswered. Count actual answers. For decisive pairs report hits, misses, abstentions and coverage. Compare methods on shared predictions for the same pairs.
