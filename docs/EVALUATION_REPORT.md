# Evaluation report: Ẹ̀rí

> Organisers' template: `docs/05_templates/EVALUATION_REPORT_TEMPLATE.md`. This file is the "Evidence" item of
> the submission package (metrics with test-set description, screenshots or recording, failure cases).
> Image numbers are from the seed-0 run, with negatives reviewed by the team on 2 Dec 2026. Claim numbers are from the run of 4 Dec 2026.

## 1. Objective and success criteria

Track 1 brief, problem statement 1B extended to images. Success: the original of a re-shared copy is ranked first
(recall@1) and in the top 5 (recall@5); unseen images are not matched (false match rate, false strong rate);
reviewer time is saved. Track 1 also asks for precision and recall per language, calibration and abstention,
time-to-triage saved, and robustness to paraphrase, typos and code-switching.

## 2. Test data

- Archive: 736 images from 636 articles, 4 outlets, published 1 Jan 2023 to 27 Nov 2026.
- Queries: a seeded random sample of 30 archive images × 8 degradations = 240 queries, stamped TEST SAMPLE.
- Negatives: 181 images from fact-checks published 2019–2022.
- Held-out guarantee and leakage checks: negatives come from an earlier window; near-copies of archive items
  (hash distance ≤ 4) removed automatically. Seed: 0.

## 3. Baselines

Baseline: rank archive items by the smaller of the pHash and dHash distances and count a match at distance
≤ 8 (the pipeline's own hash rule); no ORB, no mirror search. `eval/run_eval.py` runs it on the same
queries and negatives and reports it under `baseline`.

| System | Recall@1 | Recall@5 | False match rate on negatives |
|---|---|---|---|
| pHash/dHash only | 33% (27–39%) | 33% | 1.1% (0–4%), on all 181 before review |
| Full pipeline | 95% (92–97%) | 96% | 2.9% (1.2–6.5%), of which strong 1.1% (0.3–4.1%), on 175 after review |

Negatives: 181 fact-check images from 2019–2022 (7 near-copies of archive items left out automatically).
Before review the pipeline reported 8 `strong` and 3 `possible`. Human review (team, 2 Dec 2026, corrected on
30 Dec 2026): 6 of the 8 `strong` were the same photo reused in a later fact-check, years apart and often by another
outlet (e.g. a 2020 photo of an Ondo candidate reused in 2024; PVC photos from 2021–2022 reused in 2026),
so they are correct matches and were removed from the negatives. 2 `strong` were wrong. One had 168 matched points
concentrated in 8% of the image, consistent with a shared element such as a logo or header. The other, first
counted as a reuse, is a blurred crowd photo with the INEC logo on top, matched to an image of the logo alone; a
second look on 30 Dec 2026 moved it to wrong. All 3
`possible` were wrong: 0 matched points, flagged on hash distance 6–8 alone. On the remaining 175
negatives: false strong rate 1.1% (2 of 175, 95% CI 0.3–4.1%); false match rate 2.9% (5 of 175,
1.2–6.5%). The first review reported 0.6% (1 of 174) and 2.3% (4 of 174). The baseline's 1.1% (0–4%) was measured on all 181 before review.

## 4. Results

30 queries per degradation, 240 in all. Recall@1 with Wilson 95% interval; baseline = pHash/dHash only.

| Degradation | Recall@1 (95% CI) | Recall@5 | Found | Wrong match | Baseline recall@1 (95% CI) | Baseline recall@5 |
|---|---|---|---|---|---|---|
| JPEG quality 35 | 100% (89–100%) | 100% | 100% | 0% | 100% (89–100%) | 100% |
| Half size | 97% (83–99%) | 100% | 97% | 3% | 100% (89–100%) | 100% |
| 70% centre crop | 87% (70–95%) | 87% | 87% | 3% | 0% (0–11%) | 0% |
| Caption bar | 97% (83–99%) | 97% | 97% | 0% | 23% (12–41%) | 23% |
| Phone screenshot frame | 93% (79–98%) | 93% | 93% | 3% | 0% (0–11%) | 0% |
| 5° rotation | 100% (89–100%) | 100% | 100% | 0% | 30% (17–48%) | 30% |
| Mirror | 100% (89–100%) | 100% | 100% | 0% | 10% (3–26%) | 10% |
| WhatsApp-style | 90% (74–97%) | 90% | 90% | 0% | 0% (0–11%) | 0% |
| **All** | 95% (92–97%) | 96% | 95% | 1% | 33% (27–39%) | 33% |

Average query 0.73 s, max 7.71 s over 421 queries (the first query builds the descriptor index); about 20 s
before the LSH shortlist.

Confidence intervals: Wilson 95% intervals, computed by `eval/run_eval.py` for every rate (`*_ci`), shown in
the table above. Precision and F1 per degradation are in [MODEL_CARD.md](MODEL_CARD.md#evaluation), calculated from these counts.

Ablations were not run, so the separate effect of boilerplate suppression, the spread check and the mirror search is
not measured. Calibration was not measured either.

### Language slices: caption and claim matching

Known claims: the organisers' 300 synthetic claims, 207 distinct texts, grouped into 16 claim families (one
claim told with different place names; "I heard something is wrong with X" and "My cousin says X has a
problem" are one family per subject X). Queries (`eval/claims/variants.csv`): per family 3 English
paraphrases, 2 rule-made typo versions (`eval/claims/make_typos.py`, seed 0), 2 Nigerian Pidgin rewordings,
1 mixed English–Pidgin rewording and 1 copy with a place that is not in the known claims. Unseen claims
(`eval/claims/unseen.csv`): 30 election-related claims that match no family, 20 English and 10 Pidgin.

Split: the families are shuffled with seed 0; 8 families and 15 unseen claims choose the weight and thresholds
(`--tune`), and the other 8 families (72 queries) and 15 unseen claims give every number below. Precision: the
top match is the right family, among queries that got `strong` or `possible`. Recall@1: right family as a
`strong` or `possible` top match, among all queries. Abstention: share labelled `not_found`. Wilson 95%
intervals; F1 has none. The organisers' true/false labels are not used.

| Slice | n | Precision | Recall@1 | F1 | Abstention | Baseline recall@1 | Wrong `strong` |
|---|---|---|---|---|---|---|---|
| English | 48 | 98% (89–100%) | 96% (86–99%) | 0.97 | 2% (0–11%) | 83% (70–91%) | 0 |
| Nigerian Pidgin | 16 | 93% (70–99%) | 88% (64–96%) | 0.90 | 6% (1–28%) | 75% (50–90%) | 0 |
| Mixed English–Pidgin | 8 | 100% (68–100%) | 100% (68–100%) | 1.00 | 0% (0–32%) | 100% (68–100%) | 0 |
| Paraphrase | 40 | 95% (83–99%) | 92% (80–97%) | 0.94 | 2% (0–13%) | 80% (65–90%) | 0 |
| Typo | 16 | 100% (80–100%) | 94% (72–99%) | 0.97 | 6% (1–28%) | 75% (50–90%) | 0 |
| Code-switch | 8 | 100% (68–100%) | 100% (68–100%) | 1.00 | 0% (0–32%) | 100% (68–100%) | 0 |
| Place swap | 8 | 100% (68–100%) | 100% (68–100%) | 1.00 | 0% (0–32%) | 100% (68–100%) | 0 |
| **All** | 72 | 97% (90–99%) | 94% (87–98%) | 0.96 | 3% (1–10%) | 83% (73–90%) | 0 |

Main = weight 0.4 on meaning, 0.6 on wording; `strong` from 0.733, `possible` from 0.46 (tuned on families F02,
F03, F04, F06, F10, F11, F12, F15). Test families: F01, F05, F07, F08, F09, F13, F14, F16. Run of 4 Dec 2026,
seed 0. The baseline's precision is 95% overall; its gain from the embeddings is in recall, mostly on Pidgin,
typos and paraphrases, where the wording signal alone abstains (baseline abstention 12% overall, 19% Pidgin,
25% typos).

| Unseen claims | n | Abstention | False match rate | False strong rate | Baseline false match |
|---|---|---|---|---|---|
| English | 10 | 100% (72–100%) | 0% (0–28%) | 0% (0–28%) | 10% (2–40%) |
| Nigerian Pidgin | 5 | 80% (38–96%) | 20% (4–62%) | 0% (0–43%) | 0% (0–43%) |
| **All** | 15 | 93% (70–99%) | 7% (1–30%) | 0% (0–20%) | 7% (1–30%) |

**8-bit model (live site).** The same run with `ERI_EMBED_VARIANT=int8` (the model's 8-bit export,
`onnx/model_quint8_avx2.onnx`, same revision and thresholds; 28 Dec 2026, seed 0, Apple M1): every known-claim
row above is identical (precision, recall@1, abstention, no wrong `strong`). Unseen claims: English abstention
90% (60–98%), false match 10% (2–40%), one more `possible` than the full model; Pidgin unchanged (abstention 80%,
false match 20%); all 15: abstention 87% (62–96%), false match 13% (4–38%); false strong 0% for both models.
Command: `ERI_EMBED_VARIANT=int8 python -m eval.run_claims_eval --out eval/results/claims_int8.json`.

Limits of this test: the queries are synthetic and were drafted with AI assistance; many keep the template's
words, which favours the wording signal. The Pidgin and mixed rows were reviewed by Ogundokun EL Mustapha Abimbola (Team Ẹ̀rí) on 4 Dec 2026 (one reviewer;
4 of 58 texts corrected). Slices of 8–16 queries give wide intervals. Real captions and forwarded messages were not tested.

### Real viral copies

Method (`eval/run_realpairs.py`): copies that really circulated, as shown in published Nigerian fact-checks, are
searched against the originals the fact-checkers traced them to. The archive holds those originals plus unrelated
fact-check images as distractors, so the original has to beat them. Recall@1 counts the original ranked first with a
`strong` or `possible` label, as above. For each copy, whether Google Lens found the original from the same copy is
checked by hand and recorded next to it. Candidate cases (Dubawa, CDD, TheCable, ICIR, Africa Check; recycled and
edited photos) are listed in `eval/realpairs_candidates.csv`. The images stay on the team's machine (AGENTS.md rule 10).

Results (30 Dec 2026, part search off): 6 pairs, all recycled photos: P02 (Dubawa), P08 (ICIR), P13, P14, P15
(FactCheckHub) and P17 (Africa Check). The archive held the 7 originals (P02 has two) and 1 distractor, a different
photo of the same Kwankwaso rally as P14. Recall@1 **4 of 6, 67% (30–90%)**; recall@5 the same; wrong match **0 of 6
(0–39%)**. Found: a 2019 news page screenshot under a cookie banner (P08), a tweet screenshot (P13), a 165 px copy
under the fact-checker's stamp (P14) and one photo inside a 5-photo collage (P17). Missed: P02 (a tweet holding 4
photos) and P15 (a WhatsApp screenshot of 2 panels), both photos split into panels inside a screenshot. Google Lens
was checked by hand on 1 pair (P14): both found it. With 6 pairs and an archive of 8 items the intervals are wide,
and "no wrong match" says little; more pairs and a larger set of distractors are needed.

Two more candidates were "same event, different photo" (P14's first two originals, from Premium Times and a blog):
Ẹ̀rí returned `not_found` (0 matched points) for both, which is correct, since it matches the same photo only. Both
became distractors.

**Experiment: part search (off).** To catch photos split into panels, the matcher was given an optional step that
also tries halves and quarters of the query when nothing is `strong` (`ERI_PART_SEARCH=1`). On the real pairs it
found all 6 (P02 and P15 too). On the full eval (archive of 738, seed 0) recall@1 was 96% (93–98%) against 95%,
but the negatives gained 3 `strong`: on review, 1 was the same photo reused and 2 were unrelated images that both
carried FactCheckHub's "False" stamp, which a quarter of the image had matched. Mean query time rose from 0.73 s to
1.95 s. It stays off. A fix to try after submission: remove fact-checkers' stamps as boilerplate, or let a part
reach `possible` at most.

## 5. Human-in-the-loop impact

Not measured. There was no timed comparison of tracing with and without Ẹ̀rí, so no time saving is claimed. Agreement
between reviewers' decisions and Ẹ̀rí's top candidate, and the share of matches that need review, were not measured
either. The plan is timed checks with fact-checkers on their own past cases.

## 6. Robustness

Covered: the 8 degradations above for images; paraphrase, typos and code-switching for claims. Not tested: heavy
edits, large overlays, AI-regenerated images, collages beyond the real pairs above, and
Telegram or the web app on a slow connection.

## 7. Usability and accessibility testing

No usability test with participants was done, and no outside fact-checker has used the tool yet. The web pages were
checked by the team in a test browser from 320 to 1600 px wide, light and dark. A formal WCAG 2.2 AA check was not
done.

## 8. Failure cases

- Shared element, not the same photo: 168 matched points packed into 8% of the archive image (the
  spread minimum) produced a wrong `strong`. Likely an INEC logo or website header appearing in too few
  archive images to be removed as boilerplate.
- INEC logo over a different photo: a blurred crowd photo carrying the INEC logo got `strong` against an image of
  the logo alone. First counted as a reuse; corrected on 30 Dec 2026.
- Hash-only `possible`: three unrelated images flagged on hash distance 6–8 with 0 matched points, one
  only after mirroring. Likely flat graphics or plain backgrounds.
- Photos split into panels inside a screenshot (real pairs P02 and P15): no single fit covers the panels, so the
  copy is `not_found`. Part search found both but was switched off (see Real viral copies).
- Thresholds were not changed on these cases, to avoid tuning on the test set. Candidate fixes for
  after submission: a higher spread minimum for `strong`, and a stricter hash-only rule.

No screenshots of these cases: they are real published images, and test copies are never published
(AGENTS.md rule 10). The failures are described in text; screenshots and the demo use synthetic scenes only.

**Claim matching: unseen Pidgin claim matched as `possible`** (run of 4 Dec 2026, seed 0, test split; fully
synthetic text).
- Query (`unseen.csv`, U23, `pcm`): "Soldiers go dey every polling unit for Kano LGA-3 tomorrow." It matches no
  claim family.
- Top candidate: F03, "Polling unit in Kano LGA-3 opened on schedule, per the observer checklist." (CLM-0026),
  labelled `possible`: meaning similarity 0.489, wording similarity 0.457; weighted score 0.470 against the
  `possible` threshold of 0.46. Second: F15, "My cousin says the polling unit in Kano LGA-3 has a problem,
  nobody knows what." (meaning 0.436, wording 0.414).
- Likely cause: the same place name and "polling unit" lift both signals, though the claims say different
  things. Both signals are moderate, so the reviewer sees a weak `possible`, not a `strong`.
- Not changed, to avoid tuning on the test set. Candidate fix after submission: reduce the weight of place
  names in the wording signal, or require a minimum meaning similarity for `possible`.

## 9. Reproducibility

```bash
python -m eri.cli build --manifest data/manifest.csv --images data/images --archive data/archive
python -m eval.run_eval --archive data/archive --images data/images \
    --negatives data/negatives_src/images --sample 30 --seed 0
python -m eri.claims download              # once, about 470 MB
python -m eval.run_claims_eval --tune      # weight and thresholds from the tuning families
python -m eval.run_claims_eval             # test families only; writes data/claims_eval_results.json
```

Real viral copies: `python -m eval.fetch_realpairs` downloads each listed fact-check's images, with captions, into
`data/realpairs/raw/<pair_id>/`. A person picks the viral copy and the original from each folder (or finds the original
at the source the fact-check names) and puts them in `data/realpairs/queries/` and `data/realpairs/originals/` (and distractors in
`data/realpairs/distractors/`), copy `eval/realpairs_candidates.csv` to `data/realpairs/pairs.csv` with the file names
filled in, then run `python -m eval.run_realpairs --root data/realpairs`.

Environment: Linux 6.18 under WSL2 (Windows), Python 3.14.4, Intel Core i5-7300U @ 2.60 GHz. Runtime: 0.73 s mean per query, 7.71 s max (421 queries);
total wall time was not recorded.

## 10. Conclusion and next steps

On this test, Ẹ̀rí ranked the right original first for 95% (92–97%) of altered copies, against 33% (27–39%) for image
fingerprints alone. It is weakest on 70% centre crops (87%, 70–95%). For captions and claims it found the right known
claim for 94% (87–98%) of rewordings, and for 88% (64–96%) of those in Nigerian Pidgin. Two of 175 unrelated images got a
wrong `strong`, so a person must check every match.

The tests are small and the copies and rewordings are synthetic, so real results could differ. Next steps: a test on
real viral copies, timed checks with fact-checkers, ablations and the fixes listed in section 8.

Real-world validation needs a partner fact-checking organisation, outlet permissions and a larger
set of real viral copies paired with their originals.
