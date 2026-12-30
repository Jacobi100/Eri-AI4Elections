# Safety, Privacy and Limitations Statement: Ẹ̀rí

> Organisers' template: `docs/05_templates/SAFETY_AND_LIMITATIONS.md`. Carried over from
> `docs/model_card_v0.1.docx` (Part B). Likelihood and impact are the team's own estimates.
> Items marked **planned, not built** must either be built or stay marked as planned at submission.

## 1. Compliance with hackathon rules

- [x] No live or institutional system accessed or tested. INEC and IReV domains are blocked in the collector's
      code and covered by a test.
- [x] Only synthetic, public or authorised data: published fact-check pages, synthetic test copies, and the
      organisers' synthetic pack. No voter register, no biometrics.
- [x] Nonpartisan; no persuasion or microtargeting.
- [x] Human oversight for consequential decisions: every match is confirmed or rejected by a named reviewer.

| Rule (general rules and Track 1) | How Ẹ̀rí complies |
|---|---|
| Tools flag, assist or inform; they do not declare results | Reports give matches and differences for human review. No verdict or fraud wording; outlet verdict labels are stripped from titles (`eri/wording.py`) |
| No auto-removal or public labelling of speech as false without human review (Track 1 red line) | No automatic actions of any kind |
| No political-opinion profiling | No user profiles are built |
| No creation of deceptive content | Test copies are stamped TEST SAMPLE, kept private and never published |
| Real fact-checks only if licence permits and personal data is excluded | See section 3 and [DATASHEET.md](DATASHEET.md). Not settled: no mentor advice and no outlet permission is recorded as of 16 December 2026. The archive is private and its images are not redistributed |
| Disclose AI-tool assistance | [MODEL_CARD.md](MODEL_CARD.md), Ethical and legal considerations |

## 2. Risk register

| Risk | Who could be harmed | Likelihood | Impact | Mitigation | Residual |
|---|---|---|---|---|---|
| False positive: genuine footage labelled as old | Witnesses, communities, honest reporters | Medium | High | Side-by-side evidence, a `possible` band, human confirmation, no verdict wording | Medium; depends on reviewer care |
| False negative: missed match read as proof of newness | Public, fact-checkers | Medium | Medium | "Not found in archive of N items" wording; reviewer guidance | Medium |
| Bias against a language or group | Speakers of Nigerian languages; regions with few fact-checks | Medium | Medium | Claim matching reported per language (English, Pidgin, mixed) with intervals; `not_found` when unsure; Hausa, Yoruba and Igbo not claimed; image results by election or outlet not measured | Medium |
| Privacy breach or re-identification | People shown in election photos | Low | High | No face recognition; uploads deleted after 24 hours; archive keeps fingerprints and links | Low |
| Misuse by bad actors: discrediting real incidents, attacking opponents | Public, institutions | Medium | High | The fact-check archive is limited to verified fact-checkers; guests get a sample archive only, enforced in code; nonpartisan design; audit log; limits on checks, guests and wrong keys | Medium |
| Adversarial manipulation: edits made to defeat matching (collage, heavy crop, overlays, AI regeneration) | Public | Medium | Medium | Mirror search, crop-robust local features, `possible` band; listed openly as a limitation | Medium |
| Archive poisoning by wrong confirmations | Fact-checkers, public | Low | High | Reviewer identity logged; second review for contested items (**planned, not built**); decisions reversible | Medium |
| Over-reliance on the tool (automation bias) | Public | Medium | Medium | Every report says "This tool reports evidence. A person decides."; top 5 candidates shown, not only the best | Medium |
| Result-sheet differences read as fraud | Voters, INEC, candidates | Low | High | Not built. Any later version: synthetic sheets only, and wording that says differences for human review | Low |
| Copyright objection | Outlets | Medium | Medium | Archive images never published; removal on request. Outlet permission not recorded yet | Low to medium |
| Credential or data compromise | Fact-checkers, uploaded media | Low | Medium | API keys per reviewer, secrets in `.env`, audit log. Hashed credentials and encrypted storage **planned, not built** | Low to medium |
| Outage on election night | Fact-checkers | Low | Medium | Core matching runs offline on a local archive; manual workflow stays in place | Low |

## 3. Privacy and data protection

- **Personal data collected:** none as fields. Guests have a random name, no account. Photos and texts people send can contain personal data; guests are asked not to send private photos, only the sender can see them, and they are deleted after 24 hours or when a guest signs out. Bot and web users are not profiled; no phone numbers stored.
  The only stored preference is the reply language (English or Pidgin), kept against the reviewer name in the
  API database (`reviewer_settings`), never against a Telegram account.
  Uploaded media may show people; it is deleted after 24 hours unless a reviewer saves it (`eri/retention.py`).
  Text sent for claim matching is kept the same way (`uploads/<id>.txt`, deleted after 24 hours); the stored
  report keeps only the matched known claims and their signals, not the text.
- **Archive:** published fact-check images may show faces of private people. No identification is done. The
  product uses fingerprints, links and metadata. Original images stay on team machines and are never committed
  or published. The archive also keeps a small thumbnail per item (longest side 320 px, JPEG) for the
  side-by-side view; it lives with the archive under `data/` and is never published or committed.
  A confirmed upload joins the archive only as fingerprints and a thumbnail; the upload itself is still
  deleted after 24 hours.
- **Lawful basis:** not settled: no advice from a legal or data-protection mentor is recorded. It must be agreed before any pilot.
- **Minimisation and retention:** 24-hour upload deletion; no original images in the product.
- **Access controls:** per-reviewer API keys in the prototype. The web review screen exchanges the key once for a signed, HttpOnly, SameSite=Strict session cookie (12 hours) holding only the reviewer name, with CSRF tokens on every form and a strict Content-Security-Policy; a submitted image is shown only to the reviewer who sent it. The public landing page takes no uploads: its demo runs in the visitor's browser on built-in sample photos. The camera opens only when a reviewer presses Take photo, without sound; a photo taken this way is an upload like any other (24-hour deletion). Two preference cookies hold only `en` or `pcm` (`eri_lang`) and `light` or `dark` (`eri_theme`). Guests' checks, new guests and wrong keys are limited, and photos wait in a short line. Network addresses are used only for these counts, in memory, and forgotten within an hour. On Render the address comes from the header Cloudflare sets (`ERI_CLIENT_IP_HEADER`), not from X-Forwarded-For, which a sender can fill in; on Azure it still comes from X-Forwarded-For, so there a sender can fake it. One address can use at most a third of the guests' shared hourly limit. The limits slow abuse but do not stop a determined attacker with many addresses. Very large pictures are refused before they are opened. The public site holds no reviewer keys. A guest's photo is kept only as a smaller copy without hidden file details such as location. Real logins with hashed credentials **planned**.
- **Nigeria Data Protection Act 2023:** minimisation, purpose limitation, retention limits, access control.

## 4. Known limitations

- Images and text (captions and claims) work in this version. Video matching and the EC8A comparator are not built.
- The Azure site compares captions with the language model's 8-bit version, which matched the organisers' test claims as the full model did but labelled one more unseen English claim `possible` ([evaluation report](EVALUATION_REPORT.md)). The Render backup compares them by wording only, because its free plan has too little memory.
- Claim matching knows only the organisers' 207 synthetic claims (16 families). It says which known claim a
  text resembles; it says nothing about whether either is accurate. A claim outside the set is "not found",
  which does not make it new.
- Claim matching was tested only on synthetic text drafted with AI assistance; real captions and forwarded
  messages were not tested. Nigerian Pidgin is covered by a model not trained on it; English–Pidgin mixing is
  tested on 8 queries. Hausa, Yoruba and Igbo are not tested and not supported.
- Similar claims about different places match each other: a reviewer must check the place in the matched
  text.
- The archive covers only what fact-checkers already published: 4 outlets, mostly English, mostly recent state
  elections. TheCable Fact Check could not be collected.
- Heavy edits, collages, large overlays and AI-regenerated images were not tested and can defeat matching.
  AI-generated images with no earlier original are always "not found".
- Flat graphics and look-alike scenes (crowds, queues, polling units) match less reliably.
- A shared logo or header can produce a `strong` match between different photos when the matched
  points sit in a small area; the separate spread signal shows this to the reviewer.
- Flat graphics can produce a `possible` match on hash distance alone with no matched points.
- Thresholds were set on small tests and checked unchanged on a sample of 30 archive images; each figure could
  be several points off.
- Synthetic degradations do not fully reproduce real WhatsApp re-shares.
- Media that spread only on closed platforms is found only if a fact-checker already archived it.
- The tool knows nothing about what happened at a polling unit.

## 5. Conditions for further testing

- A written agreement with a fact-checking organisation, with its own reviewers.
- Written permission from outlets whose media is indexed.
- Written authorisation from INEC before any access to IReV or any production system.
- An independent security and privacy review, and a legal review under the NDPA 2023.
- A named complaints process (acknowledge within two working days).
- User research: timed checks with fact-checkers on their own past cases against their current Lens and InVID
  routine. No fact-checker had tested the tool by 16 December 2026.
- Validation on real viral copies paired with their originals. None has been done; the number is to be agreed with the
  partner.

## 6. Statement

"This prototype is not approved for operational electoral deployment."

Signed: Mustopha Hammed (team lead, Team Ẹ̀rí), 17 December 2026
