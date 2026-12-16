<div align="center">

# Ẹ̀rí

### Old photos. New captions. Ẹ̀rí finds where they came from.

**Evidence-retrieval for Nigerian election fact-checkers.** Ẹ̀rí ("evidence" in Yoruba) shows a fact-checker, in
seconds, where a viral election photo or claim has appeared before, even after it has been cropped, captioned,
compressed or flipped, and lays the evidence out side by side.

**It gives evidence. A person decides.**

<br>

[**▶&nbsp; Try the live demo**](https://eri-ai4election-fghtftbaeugxeah0.southafricanorth-01.azurewebsites.net) &nbsp;·&nbsp;
[Watch the video](#3-demo) &nbsp;·&nbsp;
[Run it yourself](#4-quick-start) &nbsp;·&nbsp;
[Read the docs](#documentation)

<br>

![Track 1](https://img.shields.io/badge/AI4Elections_2026-Track_1-0b7a4b)
![Problem 1B + 1D](https://img.shields.io/badge/problem-1B_%2B_1D-0b7a4b)
![Status: prototype](https://img.shields.io/badge/status-prototype-orange)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB)
![Languages: English, Pidgin](https://img.shields.io/badge/languages-English_%7C_Pidgin-blue)
![Licence: MIT](https://img.shields.io/badge/licence-MIT-lightgrey)

</div>

> Ẹ̀rí traces a viral election photo or claim back to where it appeared before. The aim is for fact-checkers to answer
> in minutes instead of hours. **Track:** 1 | **Team:** Ẹ̀rí | **Status:** Prototype

<img src="docs/images/result-desktop.jpg" alt="A Strong match report: the submitted copy and the archive original side by side, with numbered matched points on both">

---

## Submission at a glance

Each item of the hackathon's minimum submission package
([general rules](https://github.com/Rise-Networks-AI-Labs/-AI4Elections-Hackathon/blob/main/docs/01_technical_briefs/00_general_challenge_rules.md)),
and where to find it.

| Requirement | Where it is |
|---|---|
| Working prototype | Live on [Azure](https://eri-ai4election-fghtftbaeugxeah0.southafricanorth-01.azurewebsites.net) and [Render](https://eri-topx.onrender.com); runs locally with [one command](#4-quick-start) |
| Public repository, open licence | This fork of the hackathon template; code [MIT](LICENSE), documentation CC BY 4.0 |
| Problem statement (≤ 1 page) | [docs/PROBLEM_STATEMENT.md](docs/PROBLEM_STATEMENT.md) |
| Methodology | [How it works](#6-how-it-works) and the [model card](docs/MODEL_CARD.md) |
| Evidence: metrics, screenshots, failure cases | [Results](#7-results) and the [evaluation report](docs/EVALUATION_REPORT.md) |
| Model / system card | [docs/MODEL_CARD.md](docs/MODEL_CARD.md) |
| Safety and limitations | [docs/SAFETY_AND_LIMITATIONS.md](docs/SAFETY_AND_LIMITATIONS.md) |
| Datasheet | [docs/DATASHEET.md](docs/DATASHEET.md) |
| Demo video (≤ 3 minutes) | [Demo](#3-demo) |

## Contents

1. [Problem](#1-problem)
2. [What it does (and does not do)](#2-what-it-does-and-does-not-do)
3. [Demo](#3-demo)
4. [Quick start](#4-quick-start)
5. [Data](#5-data)
6. [How it works](#6-how-it-works)
7. [Results](#7-results)
8. [Safety, privacy and limitations](#8-safety-privacy-and-limitations)
9. [Accessibility and languages](#9-accessibility-and-languages)
10. [Running the full system](#10-running-the-full-system)
11. [Deployment](#11-deployment)
12. [Judging criteria](#12-judging-criteria)
13. [Roadmap](#13-roadmap)
14. [Team and contributions](#14-team-and-contributions)
15. [Licence and acknowledgements](#15-licence-and-acknowledgements)

---

## 1. Problem

**Who is affected.** Fact-checkers at FactCheckHub (ICIR), Dubawa, CDD and the Nigerian Fact-Checkers' Coalition,
especially in election-day situation rooms, and through them, every voter who sees a recycled photo presented as
today's news.

**What breaks today.** Old photos come back at every Nigerian election with new captions. Photos shared as thugs
disrupting the 2024 Edo election were
[from the 2019 and 2023 elections](https://factcheck.thecable.ng/fact-check-images-alleging-disruption-of-edo-election-are-from-2019-2023-polls).
Fact-checkers trace each copy by hand, with general-purpose reverse-image search that struggles once a photo has
been cropped, captioned or screenshotted, and there is no shared, searchable memory of what has already been traced.

**Why it matters.** A recycled photo of violence can keep voters at home or provoke clashes in the hours it takes to
trace it. The faster the source is found, the sooner a correction can reach the people who saw it.

**Brief and problem IDs.** Track 1, AI and Trustworthy Electoral Information. Ẹ̀rí answers problem statement
**1B (claim matching)**, extended to images, and follows **1D**'s principle of giving no fake/real verdict. See the
[Track 1 brief](https://github.com/Rise-Networks-AI-Labs/-AI4Elections-Hackathon/blob/main/docs/01_technical_briefs/track1_information_integrity.md)
and our [problem statement](docs/PROBLEM_STATEMENT.md).

## 2. What it does (and does not do)

**It does**

| Capability | Detail |
|---|---|
| Finds the earlier photo | After cropping, captions, screenshots, compression, small rotations or mirroring |
| Shows the evidence side by side | Up to 12 numbered matched points on both images, plus the source, date and a link to the original page |
| Keeps each signal separate | Matched points, spread, hash distance and mirroring are shown individually. There is no combined score |
| Matches captions and claims | English, Nigerian Pidgin or a mix, against known claims, by wording and by meaning |
| Leaves the decision to a person | The submitting reviewer confirms or rejects. Confirmed photos join the archive under the reviewer's name, so the next copy is found directly. Every decision is logged |
| Runs where fact-checkers work | Web app on phones and computers, in English or Pidgin, light or dark, and a Telegram bot |
| Can be tried by anyone | Guest access on a sample archive of 24 openly licensed photos |

**It does NOT**

- say that an item is true, false, fake or genuine, or allege fraud. The only labels are **Strong match**,
  **Possible match** and **Not found**;
- treat "Not found in archive of N items" as a sign that an item is new or authentic;
- recognise faces, identify or track people, or monitor private groups or messages;
- post, report, label or remove anything by itself;
- connect to INEC, IReV or any live electoral system;
- handle video or result sheets (EC8A). Neither is built; both are on the [roadmap](#13-roadmap).

Every report carries this note: **This tool reports evidence. A person decides.**

## 3. Demo

| | |
|---|---|
| **Live site (Azure)** | <https://eri-ai4election-fghtftbaeugxeah0.southafricanorth-01.azurewebsites.net>, hosted in the organisers' Rise Networks Azure environment |
| **Live site (Render, backup)** | <https://eri-topx.onrender.com>. It sleeps when idle, so the first visit can take about a minute |
| **Video (3 minutes or less)** | `[fill in: link]` |

Both sites run the 24-photo sample archive with guest access only. No account is needed.

**Try it in two minutes**

1. Open the site, press **Try it as a guest**, then **Continue as guest**.
2. Under "No photo? Try one of these", choose **Cropped** or **Flipped**. Compare the numbered points on the two
   pictures, and the separate signals under them.
3. Press **Confirm candidate 1** or **None of these match**. On the sample archive this is practice: nothing is added.
4. Go back to **Check** and choose **Not in the archive** to see how Ẹ̀rí reports finding nothing.
5. Open **A caption or claim** and enter: `Dem don move voting go next week for Kano LGA-2`
6. Switch the interface to Pidgin with the globe at the top right.

<img src="docs/images/result-phone.jpg" width="280" alt="The same result on a phone, with the decision buttons pinned at the bottom">

The live sites search 24 sample photos, not the team's fact-check archive, and compare captions by wording only,
because the language model is not installed there. The [results](#7-results) below were measured on the full setup. In
one test on Render on 7 December 2026, the sample photos took about 1 second each and an uploaded photo took 4
seconds. In one test on Azure on 16 December 2026, the first search took 7.4 seconds and the next three 2.1 to 2.4.

## 4. Quick start

You need Git and Python 3.11 or later. No keys, accounts or downloads of private data are needed.

```bash
git clone https://github.com/Jacobi100/Eri-AI4Elections.git && cd Eri-AI4Elections
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m eri.demo serve
```

**Expected result:** it builds the sample archive in `data/demo` and prints a local address. Open it and press
**Continue as guest**. It also prints a one-time reviewer key and the folder holding the four test photos.

**Tested on:** Ubuntu 26.04 (WSL2) with Python 3.14.4. CI runs lint and the full test suite on Ubuntu with
Python 3.11 on every push and pull request.

Optional: to match captions by meaning as well as wording, download the language model once (about 470 MB):

```bash
python -m eri.claims download
```

## 5. Data

| Dataset | Source and licence | Type | In this repository? |
|---|---|---|---|
| Fact-check archive: 736 images from 636 articles | Public pages of 4 Nigerian fact-checking outlets; images belong to the outlets | Public | No. Private to the team; the app's archive holds only fingerprints, thumbnails and source details |
| Sample archive: 24 photos, plus 4 test photos | Wikimedia Commons, open licences, credited in `eri/demo/*.csv` | Public | Yes |
| Known claims: 207 texts in 16 families | Organisers' synthetic pack, CC BY 4.0; true/false labels removed on import | Synthetic | Yes |
| Caption test texts | Written by the team with AI help; Pidgin reviewed by a team member | Synthetic | Yes, `eval/claims/` |
| Altered test copies | Generated by `eval/degrade.py` and stamped `TEST SAMPLE` | Synthetic | No; generated locally |

**No voter register, no biometrics and no live-system data.** Published photos can show people, including private
people; Ẹ̀rí does not identify them or store details about them. The collector only reads public fact-check pages, pauses 2–3 seconds between requests,
identifies itself as a research prototype and blocks INEC and IReV addresses in code. See the
[datasheet](docs/DATASHEET.md).

## 6. How it works

### Architecture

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

### Photo matching

1. **Shortlist.** In archives of more than 100 items, distinctive points (ORB features, in a FLANN LSH index) and
   image fingerprints (pHash, dHash) pick the likely candidates.
2. **Compare geometry.** Points on the two pictures are paired (ratio test, one match per archive point), then
   RANSAC checks whether one picture could really be a crop, resize or rotation of the other. A plausibility check
   rejects degenerate fits, and the query is also tried mirrored.
3. **Guard against look-alikes.** Logos and banners shared by many archive images are removed when the archive is
   built, so they never count as evidence, and the matched points must cover at least 8% of the archive image.

| Label | Rule |
|---|---|
| Strong match | At least 25 matched points and 8% spread |
| Possible match | At least 12 matched points and 8% spread, or hash distance of 8 or less |
| Not found | Everything else |

### Caption and claim matching

Wording similarity (character 3–5-gram TF-IDF) is combined with meaning similarity from
`paraphrase-multilingual-MiniLM-L12-v2`, run locally through ONNX Runtime. Both scores are shown separately. Thresholds
were tuned on 8 claim families and every reported number comes from the other 8. When the match is weak, Ẹ̀rí says it
found no close match.

### Tech stack

| Layer | Technology |
|---|---|
| Matching | Python, OpenCV (ORB, RANSAC, FLANN LSH, pHash and dHash fingerprints), NumPy, scikit-learn, ONNX Runtime |
| Service | FastAPI, SQLite (reports, decisions, audit log), Jinja2 templates |
| Front end | Plain HTML and CSS; app pages use about 10 KB of JavaScript and work without it; self-hosted Be Vietnam Pro font |
| Channels | Web app; Telegram bot over the Bot API (`httpx`, long polling) |
| Quality | pytest (offline, synthetic and openly licensed images only), ruff, GitHub Actions CI |
| Hosting | Azure App Service (Linux, Python 3.11) and Render |

No photo or text is sent to an outside AI service.

### API

Full interactive documentation is served at `/docs` when the app is running. Reviewer calls send an `X-API-Key`
header.

| Method and path | Purpose |
|---|---|
| `POST /submit` | Upload a photo; returns a report with the top 5 candidates |
| `GET /reports/{id}` | Fetch a stored report |
| `POST /reports/{id}/decision` | The submitting reviewer confirms or rejects a candidate (audit-logged; anyone else gets 403) |
| `POST /claims/match` | Match a caption or claim against the known claims |
| `GET /items/{id}/thumbnail` | Small preview of an archive item for the side-by-side view |
| `GET`, `PUT /me/settings` | The reviewer's interface language |
| `GET /healthz` | Health check for the hosting platform |
| `/app/...` | The web review screen |

### Repository layout

```text
eri/
  matcher/     photo fingerprints, features, archive and the matching pipeline
  claims/      caption and claim matching (wording + meaning)
  api/         FastAPI service: submit, reports, decisions, claims
  web/         review screen and landing page (templates, i18n, static assets)
  bot/         Telegram bot (English and Pidgin)
  collect/     polite collector for public fact-check pages
  demo/        24-photo sample archive and the guest demo
  guests.py, limits.py, retention.py   guest isolation, rate limits, 24-hour deletion
eval/          degradations, image and caption evaluations
tests/         more than 300 offline tests; media generated by tests/synthetic.py
docs/          problem statement, model card, datasheet, safety, evaluation, guide
render.yaml    Render deployment (sample archive, guests only)
```

The [model card](docs/MODEL_CARD.md) has the full method and the [guide](docs/GUIDE.md) covers every component.

## 7. Results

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
rates were calculated, the team reviewed the 8 Strong matches among 181 candidate images and removed 7 that were the
same photo reused later. The [evaluation report](docs/EVALUATION_REPORT.md) has every slice, the failure cases and how
to repeat the tests.

## 8. Safety, privacy and limitations

**Human oversight points**

| Point | Control |
|---|---|
| Every report | Shows archive size, last update, top 5 candidates and "This tool reports evidence. A person decides." |
| Decision | Only the reviewer who submitted an item can confirm or reject it, once; every decision is written to the audit log with their name |
| Learning | Nothing joins the archive without a named reviewer's confirmation |
| Actions | Ẹ̀rí never posts, reports, labels or removes anything |

**Privacy and security**

- **Short storage.** Uploads are deleted after 24 hours by a scheduled job (Nigeria Data Protection Act 2023,
  data minimisation). The archive keeps fingerprints, small thumbnails, links and dates, not original images.
- **Guests stay separate.** Guests use only the sample archive, see only their own checks, and their data is deleted
  after 24 hours or when they sign out. Guest decisions are practice and change nothing.
- **Hardened for public use.** Rate limits on checks and sign-in attempts, upload and image-size checks, signed
  `HttpOnly` cookies, CSRF tokens on every form, and a strict Content-Security-Policy.
- **Secrets stay out of the repository.** Configuration comes from `.env`; the public sites run with no reviewer
  keys at all.

**Main limitations:** Ẹ̀rí can only find what is already in its archive; a shared logo or a plain background can cause
a wrong match; video and result sheets are not handled; and no outside fact-checker has tested it yet. Hashed
credentials, encrypted storage and an independent review are required before any real-world pilot. See
[safety and limitations](docs/SAFETY_AND_LIMITATIONS.md).

## 9. Accessibility and languages

| | Status |
|---|---|
| English | Web app, bot and caption matching |
| Nigerian Pidgin | Web app, bot and caption matching. A team member reviewed the Pidgin in the bot (5 December 2026) and on the web pages (7 December 2026) |
| Hausa, Igbo, Yoruba | Not supported or tested yet |
| Screens | Every page checked from 320 to 1600 px wide, light and dark, in a test browser |
| WCAG 2.2 AA | Not formally audited yet. The app is built for keyboard use, has visible focus and a skip link, and follows the device's reduced-motion setting |
| Slow connections | The landing page downloads about 450 KB, photos and fonts included, cached for a week. App pages load about 30 KB of CSS, 10 KB of scripts and up to four fonts of about 36 KB, before any photos. The Telegram bot replies in plain text |

## 10. Running the full system

### With your own archive

```bash
cp .env.example .env                    # set reviewer keys and a session secret; never commit .env
uvicorn eri.api.main:app --reload       # landing page at /, review screen at /app, API docs at /docs
python -m eri.bot                       # Telegram bot; needs the API running and a bot token
python -m eri.retention                 # deletes uploads older than 24 hours; schedule it hourly
```

### Build and search an archive

```bash
python -m eri.collect --since 2023-01-01 --max-articles 300 --out data --dry-run   # list only; then without --dry-run
python -m eri.cli build --manifest data/manifest.csv --images data/images --archive data/archive
python -m eri.cli query path/to/photo.jpg --archive data/archive
python -m eri.claims query "Dem don move voting go next week"
```

### Test and evaluate

```bash
pytest -q                               # offline; synthetic and openly licensed images only
ruff check .
python -m eval.run_claims_eval          # caption matching, per language
python -m eval.run_eval --archive data/archive --images data/images \
    --negatives data/negatives_src/images --sample 30      # needs a collected archive
```

### Settings

| Setting in `.env` | Purpose |
|---|---|
| `ERI_REVIEWER_KEYS` | `name:key` pairs for reviewers. Use long random keys |
| `ERI_SESSION_SECRET` | Signs the sign-in cookie |
| `ERI_ARCHIVE`, `ERI_UPLOADS`, `ERI_MODELS` | Where the archive, uploads and language model are kept |
| `TELEGRAM_BOT_TOKEN`, `ERI_BOT_USERS` | The Telegram bot and who may use it |
| `ERI_PUBLIC_URL` | Lets bot replies link to the report on the web |
| `ERI_GUESTS` | `1` allows guests, on the sample archive only |

## 11. Deployment

Both public sites run the same configuration: the sample archive, guest access only, no reviewer keys and no
Telegram bot. The fact-check archive is never deployed.

**Azure App Service** (the organisers' Rise Networks environment, South Africa North, Linux, Python 3.11, Basic B1)

| Setting | Value |
|---|---|
| App settings | `ERI_ARCHIVE=data/demo/archive`, `ERI_UPLOADS=data/demo/uploads`, `ERI_GUESTS=1`, `ERI_SESSION_SECRET=<random>`, `OPENCV_IO_MAX_IMAGE_PIXELS=64000000`, `ERI_CV_THREADS=1`, `SCM_DO_BUILD_DURING_DEPLOYMENT=true` |
| Startup command | `python -m eri.demo build && uvicorn eri.api.main:app --host 0.0.0.0 --port 8000 --workers 1 --proxy-headers --forwarded-allow-ips='*' --no-access-log` |
| Health check | `/healthz` |
| Source | External Git, `main` of this repository. Deploys are manual (**Sync** in Deployment Center), so the judged site changes only when the team chooses |

**Render** (backup): `render.yaml` defines the service. In Render choose **New > Blueprint**, select this repository
and deploy; later merges go live once CI passes. The free plan sleeps after 15 minutes without visitors. Limits and
other details are in the [guide](docs/GUIDE.md#public-site-limits).

## 12. Judging criteria

How Ẹ̀rí addresses each criterion of the published rubric.

| Criterion (weight) | Evidence |
|---|---|
| Technical functionality and innovation (25%) | Geometry-verified matching that survives crops, captions and mirroring; 95% vs 33% for hashing alone; live on two hosts |
| Electoral relevance and practical usefulness (20%) | Built around the recycled-photo pattern seen at every Nigerian election and the fact-checker's situation-room workflow |
| Cybersecurity, privacy and responsible AI (20%) | No verdicts, human decisions with an audit log, 24-hour deletion, guest isolation, rate limits, CSP and CSRF, no live electoral systems |
| Inclusion and multilingual (15%) | English and Nigerian Pidgin in the app, bot and caption matching, with accuracy reported per language; phone-first and low-bandwidth |
| Scalability and feasibility (15%) | The LSH shortlist keeps the average search at 0.73 s on 736 images; runs on a single small server (Azure B1); the archive grows with each confirmed decision |
| Demonstration and documentation (5%) | Two live sites, a demo video, and a model card, datasheet, safety document and evaluation report in the organisers' templates |

## 13. Roadmap

Not built yet, in priority order:

1. **Fact-checker pilot** with real logins and hashed credentials, encrypted storage, and an independent review.
2. **Video:** keyframes matched against the archive, so a screen-recorded, cropped copy of an old video is traced.
3. **Hausa, Igbo and Yoruba** caption matching, with accuracy reported per language and abstention when unsure.
4. **Larger archives:** learned image embeddings for the shortlist, for archives of tens of thousands of items.
5. **Result sheets (EC8A):** differences against an official reference copy, for human review only, and only with
   written INEC authorisation.

## 14. Team and contributions

| Name | Role | GitHub |
|---|---|---|
| Mustopha Hammed | Team lead | [Alimusy](https://github.com/Alimusy) |
| EL Mustapha Abimbola | Team member | [Jacobi100](https://github.com/Jacobi100) |

Built for the Rise Networks [#AI4Elections Hackathon 2026](https://github.com/Rise-Networks-AI-Labs/-AI4Elections-Hackathon).
Ẹ̀rí is a prototype and is not approved for operational electoral use. Winning does not constitute approval for
deployment.

## 15. Licence and acknowledgements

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

---

## Documentation

| Document | What it covers |
|---|---|
| [Problem statement](docs/PROBLEM_STATEMENT.md) | The brief, the user and the need |
| [Model card](docs/MODEL_CARD.md) | Method, evaluation, limits and oversight |
| [Safety and limitations](docs/SAFETY_AND_LIMITATIONS.md) | Rules, risks and privacy |
| [Datasheet](docs/DATASHEET.md) | The archive and other data |
| [Evaluation report](docs/EVALUATION_REPORT.md) | Tests, results and failure cases |
| [Guide](docs/GUIDE.md) | Collector, API, Telegram bot and review screen |
| [Submission checklist](docs/SUBMISSION_CHECKLIST.md) | What is done and what is left |
| [AGENTS.md](AGENTS.md) | Rules for contributors and AI agents |
