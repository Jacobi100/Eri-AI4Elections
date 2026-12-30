<div align="center">

# Ẹ̀rí

### See where a viral election photo has appeared before.

Evidence for Nigerian fact-checkers, in seconds. A person decides.

**Track:** 1, AI and Trustworthy Electoral Information (1B, with 1D) | **Team:** Ẹ̀rí | **Status:** Prototype

[![Live demo](https://img.shields.io/badge/Live_demo-3730a3?style=for-the-badge)](https://eri-ai4election-fghtftbaeugxeah0.southafricanorth-01.azurewebsites.net)
[![Demo video](https://img.shields.io/badge/Demo_video-watch-3730a3?style=for-the-badge&logo=youtube)](https://youtu.be/s5LlIsXhDMk)
[![Code licence: MIT](https://img.shields.io/badge/Code-MIT-3730a3?style=for-the-badge)](LICENSE)

<img src="docs/images/result-desktop.jpg" width="820" alt="A Strong match report: the submitted copy and the archive original side by side, with numbered matched points on both">

</div>

## Problem

Old photos come back at Nigerian elections with new captions. Photos shared as thugs disrupting the 2024 Edo election
were [from the 2019 and 2023 elections](https://factcheck.thecable.ng/fact-check-images-alleging-disruption-of-edo-election-are-from-2019-2023-polls).
A photo of violence can keep voters at home or provoke clashes in the hours it takes to trace it.

Fact-checkers at FactCheckHub (ICIR), Dubawa, CDD and the Nigerian Fact-Checkers' Coalition trace each copy by hand.
General reverse-image search struggles once a photo has been cropped, captioned or screenshotted, and there is no
shared, searchable memory of what has already been traced.

Ẹ̀rí ("evidence" in Yoruba) answers problem statement **1B (claim matching)**, extended to images, and follows **1D**'s
principle of giving no verdict. See the [problem statement](docs/PROBLEM_STATEMENT.md) and the
[Track 1 brief](https://github.com/Rise-Networks-AI-Labs/-AI4Elections-Hackathon/blob/main/docs/01_technical_briefs/track1_information_integrity.md).

## What it does (and does not do)

**Does**

- **Finds the earlier photo** after cropping, captions, screenshots, compression, small rotations or mirroring.
- **Shows the evidence:** both pictures side by side with numbered matched points, plus the source, date and link. Each
  signal is shown separately, with no combined score.
- **Matches captions and claims** in English, Nigerian Pidgin or a mix against known claims, by wording and meaning.
- **Learns from people:** photos a reviewer confirms join the archive under their name, so the next copy is found directly.
- **Works where fact-checkers work:** a web app for phones and computers, and a Telegram bot.

**Does NOT**

- say an item is true, false, fake or genuine, or allege fraud. The only labels are **Strong match**,
  **Possible match** and **Not found**;
- treat "Not found in archive of N items" as a sign that an item is new or authentic;
- recognise faces, track people, or monitor private groups or messages;
- post, report, label or remove anything by itself, or connect to INEC, IReV or any live electoral system;
- handle video or result sheets (EC8A). Neither is built yet.

Every report carries this note: **This tool reports evidence. A person decides.**

## Demo

| | |
|---|---|
| **Video** (2 min 2 s) | <https://youtu.be/s5LlIsXhDMk> |
| **Earlier video** (2 min 41 s) | <https://youtu.be/d8t-y4T5NC4> |
| **Live site** (Azure) | <https://eri-ai4election-fghtftbaeugxeah0.southafricanorth-01.azurewebsites.net> |
| **Backup** (Render) | <https://eri-topx.onrender.com>. It sleeps when idle; the first visit can take about a minute |

<table>
<tr>
<td width="62%" valign="top">

**Try it in two minutes, no account needed**

1. Press **Try it as a guest**, then **Continue as guest**.
2. Under "No photo? Try one of these", choose **Cropped** or **Flipped** and compare the numbered points.
3. Press **Confirm candidate 1** or **None of these match**. This is practice: nothing is added.
4. Go back to **Check** and choose **Not in the archive** to see how finding nothing is reported.
5. Open **A caption or claim** and enter `Dem don move voting go next week for Kano LGA-2`
6. Switch to Pidgin with the globe at the top right.

The live sites search a sample archive of 24 openly licensed photos, not the team's fact-check archive. The Azure site
compares captions by meaning and wording, with the language model's 8-bit version; the Render backup compares them
by wording only. The [results](#results) were measured on the full setup.

</td>
<td align="center" valign="top">
<img src="docs/images/result-phone.jpg" width="240" alt="The same result on a phone, with the decision buttons pinned at the bottom">
<br><sub>The same report on a phone</sub>
</td>
</tr>
</table>

## Quick start

You need Git and Python 3.11 or later. No keys, accounts or private data are needed.

```bash
git clone https://github.com/Jacobi100/Eri-AI4Elections.git && cd Eri-AI4Elections
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m eri.demo serve
```

**Expected result:** it builds the sample archive and prints a local address. Open it and press **Continue as guest**.

**Tested on:** Ubuntu 26.04 (WSL2) with Python 3.14.4. CI runs lint and all tests on Ubuntu with Python 3.11.

Optional: `python -m eri.claims download` fetches the language model once (about 470 MB, or 120 MB with
`ERI_EMBED_VARIANT=int8`), so captions are also matched
by meaning. To use your own archive, the Telegram bot or the evaluations, or to deploy, see the
[guide](docs/GUIDE.md#running-the-full-system).

## Data

**No voter register, no biometrics and no live-system data.** Published photos can show people, including private
people; Ẹ̀rí does not identify them or store details about them.

| Dataset | Source and licence | Type | In this repository? |
|---|---|---|---|
| Fact-check archive: 736 images from 636 articles | Public pages of 4 Nigerian fact-checking outlets; images belong to the outlets | Public | No. Private to the team; the app's archive holds only fingerprints, thumbnails and source details |
| Sample archive: 24 photos, plus 4 test photos | Wikimedia Commons, open licences, credited in `eri/demo/*.csv` | Public | Yes |
| Known claims: 207 texts in 16 families | Organisers' synthetic pack, CC BY 4.0; true/false labels removed on import | Synthetic | Yes |
| Caption test texts | Written by the team with AI help; Pidgin reviewed by a team member | Synthetic | Yes, `eval/claims/` |
| Altered test copies | Generated by `eval/degrade.py` and stamped `TEST SAMPLE` | Synthetic | No; generated locally |

The collector reads only public fact-check pages, pauses 2–3 seconds between requests and blocks INEC and IReV
addresses in code. See the [datasheet](docs/DATASHEET.md).

## How it works

```mermaid
flowchart LR
  U[Fact-checker] --> W[Web app or Telegram bot]
  W --> A[FastAPI service]
  A --> P[Photo matcher]
  A --> C[Caption matcher]
  P --> D[(Archive: fingerprints, thumbnails, sources)]
  C --> K[(Known claims)]
  P --> R[Report: evidence only]
  C --> R
  R --> H{Reviewer decides}
  H -->|confirms a photo| D
  H --> L[(Audit log)]
```

**Photos**

1. **Shortlist.** In archives of more than 100 items, distinctive points (ORB) and image fingerprints (pHash, dHash)
   pick the likely candidates.
2. **Compare geometry.** RANSAC checks whether one picture could be a crop, resize or rotation of the other.
   Implausible fits are rejected, and the photo is also tried mirrored. If nothing matches strongly, parts of the
   picture are tried too, for a photo inside a screenshot of a chat, a tweet or a collage.
3. **Guard against look-alikes.** Logos and banners shared by many archive images are filtered out, and the matched
   points must cover enough of the picture. A shared logo can still slip through, as likely happened once in our tests.

| Label | Rule |
|---|---|
| Strong match | At least 25 matched points and 8% spread |
| Possible match | At least 12 matched points and 8% spread, or hash distance of 8 or less |
| Not found | Everything else |

**Captions and claims.** Wording similarity (character TF-IDF) and meaning similarity
(`paraphrase-multilingual-MiniLM-L12-v2`, run locally) are scored and shown separately. When the match is weak, Ẹ̀rí
says it found no close match.

**Stack.** `Python` · `OpenCV` · `scikit-learn` · `ONNX Runtime` · `FastAPI` · `SQLite` · `Jinja2` · `Telegram Bot API`
· `pytest` · `GitHub Actions` · `Azure App Service`. No photo or text is sent to an outside AI service.

The [model card](docs/MODEL_CARD.md) has the full method.

## Results

| Metric | Value (95% interval) | Test set | Notes |
|---|---|---|---|
| Photos: right original ranked first | **95%** (92–97%) | 240 altered copies of 30 archive images | Fingerprints alone: 33% (27–39%) |
| Photos: WhatsApp-style copies | 90% (74–97%) | 30 of those copies | Cropped, captioned, shrunk and compressed |
| Photos: wrong Strong match | 0.6% (0.1–3.2%) | 174 images not in the archive | 1 of 174 |
| Photos: any wrong match | 2.3% (0.9–5.8%) | Same 174 images | 4 of 174 |
| Photos: search time | 0.73 s on average | 421 searches of 736 images, on a laptop | Slowest 7.71 s, the first search |
| Captions: right claim found, all | **94%** (87–98%) | 72 synthetic rewordings of 8 held-out families | Wording alone: 83% (73–90%) |
| Captions: English | 96% (86–99%) | 48 of those | |
| Captions: Nigerian Pidgin | 88% (64–96%) | 16 of those | |
| Captions: mixed English and Pidgin | 100% (68–100%) | 8 of those | Very small test |
| Captions: unseen claims wrongly matched | 7% (1–30%) | 15 synthetic claims | 1 Possible match, no Strong match |

**Read these with care.** The tests are small, and the altered copies were made by software, not collected from
WhatsApp, so real results could differ. The weakest photo case is a 70% centre crop, at 87%. Before the false-match
rates were calculated, the team removed 7 of 181 candidate images because they were archive photos reused later. The
[evaluation report](docs/EVALUATION_REPORT.md) has every slice, the failure cases and how to repeat the tests.

## Safety, privacy and limitations

| Point | Control |
|---|---|
| Every report | Shows archive size, last update, top 5 candidates and "This tool reports evidence. A person decides." |
| Decision | Only the reviewer who submitted an item can confirm or reject it, once; every decision is written to the audit log with their name |
| Learning | Nothing joins the archive without a named reviewer's confirmation |
| Actions | Ẹ̀rí never posts, reports, labels or removes anything |

- **Privacy:** uploads are deleted after 24 hours. The archive keeps fingerprints, small thumbnails, links and dates,
  not original images. Guests see only their own checks.
- **Security:** rate limits, upload checks, signed `HttpOnly` cookies, CSRF tokens and a strict
  Content-Security-Policy. The public sites hold no reviewer keys.
- **Limitations:** Ẹ̀rí can only find what is already in its archive, a shared logo or plain background can cause a
  wrong match, and no outside fact-checker has tested it yet.
- **Needed before any real-world pilot:** hashed credentials, encrypted storage and an independent review.

See [safety and limitations](docs/SAFETY_AND_LIMITATIONS.md).

## Accessibility and languages

| | Status |
|---|---|
| English | Web app, bot and caption matching |
| Nigerian Pidgin | Web app, bot and caption matching. A team member reviewed the Pidgin in the bot (5 December 2026) and on the web pages (7 December 2026) |
| Hausa, Igbo, Yoruba | Not supported or tested yet |
| Screens | Every page checked from 320 to 1600 px wide, light and dark, in a test browser |
| WCAG 2.2 AA | Not formally audited yet. The app is built for keyboard use, has visible focus and a skip link, and follows the device's reduced-motion setting |
| Slow connections | The landing page downloads about 450 KB, photos and fonts included, cached for a week. App pages load about 30 KB of CSS, 10 KB of scripts and up to four fonts of about 36 KB, before any photos. The Telegram bot replies in plain text |

## Roadmap

Not built yet, in priority order:

1. **Fact-checker pilot**, once the safeguards above are in place.
2. **Video**, by matching keyframes against the archive.
3. **Hausa, Igbo and Yoruba** caption matching, with accuracy reported per language.
4. **Larger archives**, with learned image embeddings for the shortlist.
5. **Result sheets (EC8A):** differences for human review, and only with written INEC authorisation.

## Team and contributions

| Name | Role | GitHub |
|---|---|---|
| Mustopha Hammed | Team lead | [Alimusy](https://github.com/Alimusy) |
| EL Mustapha Abimbola | Team member | [Jacobi100](https://github.com/Jacobi100) |

Built for the Rise Networks [#AI4Elections Hackathon 2026](https://github.com/Rise-Networks-AI-Labs/-AI4Elections-Hackathon).
Ẹ̀rí is a prototype and is not approved for operational electoral use.

## Licence and acknowledgements

**Licences.** Code: MIT, see [LICENSE](LICENSE). Documentation: CC BY 4.0. Images in the fact-check archive belong to
their publishers and are never redistributed. The organisers' synthetic data is CC BY 4.0 (AI4Elections Hackathon
2026, Rise Networks); its claims are in `eri/claims/known_claims.csv` without their labels. The claim-matching model,
`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, is Apache-2.0 and is downloaded, not redistributed.

**Third-party images.** The landing page photos in `eri/web/static/img/` and the sample archive's in
`eri/demo/photos/` are not covered by the MIT licence. Each keeps its own licence, listed with its author and source
in `eri/web/landing.py` (and the page's Questions section) or `eri/demo/*.csv`. All were resized and some cropped.

**AI assistance.** Parts of the code, research and documentation were produced with the help of Claude, an AI
assistant made by Anthropic, under the team's direction. The team reviewed and tested all of it and takes
responsibility for the submitted work. The claim evaluation texts in `eval/claims/` (including the Nigerian Pidgin)
were drafted with Claude and corrected by a team member before any result was reported.

## Documentation

| Document | What it covers |
|---|---|
| [Problem statement](docs/PROBLEM_STATEMENT.md) | The brief, the user and the need |
| [Model card](docs/MODEL_CARD.md) | Method, evaluation, limits and oversight |
| [Safety and limitations](docs/SAFETY_AND_LIMITATIONS.md) | Rules, risks and privacy |
| [Datasheet](docs/DATASHEET.md) | The archive and other data |
| [Evaluation report](docs/EVALUATION_REPORT.md) | Tests, results and failure cases |
| [Guide](docs/GUIDE.md) | Full setup, settings, API, Telegram bot, deployment and repository layout |
| [Submission checklist](docs/SUBMISSION_CHECKLIST.md) | What is done and what is left |
| [AGENTS.md](AGENTS.md) | Rules for contributors and AI agents |
