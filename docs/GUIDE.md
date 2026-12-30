# Guide: running Ẹ̀rí

Details behind the short version in the [README](../README.md): collecting an archive, the API, the Telegram bot, the
review screen, settings and deployment. Run every command from the repository's main folder.

## Running the full system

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

## Building the archive

The collector reads public election fact-checks through each outlet's public WordPress REST API and
saves the images from the article body. Everything it writes goes under `data/`, which is gitignored.
Downloaded images are never committed or published.

```bash
# 1. See what would be collected. Lists articles and counts per outlet; downloads nothing.
python -m eri.collect --outlets dubawa,cdd,icir,thecable,roundcheck --since 2023-01-01 \
    --max-articles 300 --out data --dry-run

# 2. Collect. Writes data/manifest.csv, data/images/<outlet>/ and data/collect_state.json.
python -m eri.collect --outlets dubawa,cdd,icir,thecable,roundcheck --since 2023-01-01 \
    --max-articles 300 --out data

# 3. Build the archive from the manifest. Each item gets a 320 px JPEG thumbnail.
python -m eri.cli build --manifest data/manifest.csv --images data/images --archive data/archive

# An archive built before thumbnails existed: write the missing ones (nothing else changes).
python -m eri.cli thumbs --images data/images --archive data/archive
```

How the collector behaves:

- **Polite.** One request at a time, a random 2–3 s pause between requests, and never faster than a
  site's robots.txt `Crawl-delay`. Dubawa asks for 60 s, so collecting from Dubawa takes hours. The
  user agent identifies the research prototype. INEC and IReV domains are blocked in code.
- **Resumable.** `data/collect_state.json` records the articles and images already handled, so you can
  stop with Ctrl+C and rerun the same command to continue. To collect more, raise `--max-articles`.
- **Filtered.** It keeps only articles whose URL or title contains an election word. From those it
  keeps body images and the featured image only, dropping logos, icons, share buttons, ads, related-post blocks, images under
  200 px on either side, and near-duplicates.
- **No verdict labels.** Outlet labels such as "False!" or "FACT-CHECK:" are removed from titles and
  descriptions. The summary counts rows that still have a verdict word mid-title, for a person to review.
- **FactCheckHub** is collected from factcheckhub.com, ICIR's fact-checking site (outlet key `icir`).
- **Skipped outlet.** TheCable Fact Check answers automated requests with a Cloudflare challenge, so it is
  skipped and the run says so. The block is not worked around.

**Negatives for the eval.** Collect fact-checks from before the archive window into a separate folder.
They are not in the archive, so any match on them counts as a false match (near-copies of archive items
are left out automatically):

```bash
python -m eri.collect --outlets cdd,icir,roundcheck,dubawa --since 2019-01-01 --until 2022-12-31 \
    --max-articles 150 --out data/negatives_src
```

Manifest columns: `file, source_url, outlet, published, title, description` (required by `build`),
plus `image_url` and `election` (e.g. `osun-2026`, or empty when unknown).

## API and evaluation

The commands are in [Running the full system](#running-the-full-system).

### Endpoints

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

**Caption and claim matching.** `POST /claims/match` with `{"text": "..."}` (and the reviewer's
`X-API-Key`) returns a report: the label (`strong`, `possible` or `not_found`), the top 5 known claim
families with the closest known text, and two signals for each, shown separately: meaning similarity
(a multilingual sentence-embedding model, run locally) and wording similarity (character 3–5-gram
TF-IDF). "Not found" reads "No close match among N known claims", which says nothing about whether the
claim is new or accurate. The known claims are the organisers' synthetic set; their true/false labels are
never loaded or shown. Without the downloaded model, matching runs on wording only and the report says
so. The text is kept for 24 hours like an image upload; the stored report does not repeat it.

The photo eval (`eval.run_eval`) prints recall@1 and recall@5 per degradation with a Wilson 95% confidence interval, next to a
pHash/dHash-only baseline run on the same queries, and writes everything to `data/eval_results.json`.

**Review and learn (API).** Each report candidate carries its matched point pairs (`points`: query x, y and
archive x, y as fractions of each image), and `GET /items/{id}/thumbnail` returns the archive item's
thumbnail, so a review screen can show both pictures side by side. The reviewer who submitted the item
then calls `POST /reports/{id}/decision` once per report, naming the candidate by `item_id` (image reports)
or `family_id` (claim reports):

- `confirm` on an image report adds the submitted image to the archive under the reviewer's name, with the
  confirmed candidate's source details, so the next copy is found directly. Both the decision and the
  addition are written to `audit_log`.
- `confirm` on a claim report is logged only; nothing is added to the known claims.
- `reject` adds nothing and is logged.
- Only the reviewer who submitted the item may decide (403 for anyone else). A second decision on the same
  report is refused (409). If the upload was already deleted by the 24-hour job, nothing is recorded (410).

`GET /me/settings` and `PUT /me/settings` (`{"language": "en"}` or `"pcm"`) hold the reviewer's reply
language, stored against the reviewer name.

## Telegram bot

A registered fact-checker sends a photo to the bot in a private chat and gets the report back: the
summary, up to 5 candidates with outlet, date, link and each signal, the archive size and date, and
the note "This tool reports evidence. A person decides." A text message gets a claim report (the known
claims it most resembles, each with meaning and wording similarity). A photo with a caption gets two
replies, IMAGE and CAPTION, one per report.

Under each report with a `strong` or `possible` candidate there are buttons: **Confirm 1**, **Confirm 2**, …
for each such candidate and one **Reject: none match**. A tap records your decision through the API under
your reviewer name (and, for an image, adds it to the archive); the message then reads "Confirmed by <you>"
or "Rejected by <you>" and the buttons disappear. Only the reviewer who sent the item can decide, once. The
bot records a person's decision; it never decides by itself.

`/language` switches replies between English and Nigerian Pidgin. The choice is stored as a setting of your
reviewer name in the API database, not with your Telegram account. The labels (`strong`, `possible`,
`not_found`), the signal names and the note stay the same in both languages. When `ERI_PUBLIC_URL` is set,
each reply also links to the report on the web review screen.

A message that is only a control word (`confirm`, `reject`, `pidgin`, `english`, …) gets a short hint
(use the buttons under a report, or the language buttons) instead of being searched as a claim. Sentences
are always searched.

1. In Telegram, message @BotFather, send `/newbot`, and copy the token into `.env` as `TELEGRAM_BOT_TOKEN`.
2. Start the API: `uvicorn eri.api.main:app`.
3. The bot won't start with an empty user list. If you don't know your Telegram user id yet, set
   `ERI_BOT_USERS=0:<reviewer name>` for now; 0 is a placeholder that lets nobody in. Start the bot: `python -m eri.bot`.
4. Message your bot. It replies with your Telegram user id. Put it in `.env` in place of the 0:
   `ERI_BOT_USERS=<id>:<reviewer name>` (the name must also be in `ERI_REVIEWER_KEYS`), then restart the bot.

The bot answers only users in `ERI_BOT_USERS`, and only in private chats; group messages are ignored.
It stores nothing about Telegram users, and the token is redacted from its logs. Photos and text only for now.

## Review screen

The web review screen is served by the API at `/app` (spec: `docs/FRONTEND_BRIEF.md`).

1. Set `ERI_SESSION_SECRET` in `.env` to a long random string (`python -c "import secrets; print(secrets.token_urlsafe(32))"`).
2. Start the API: `uvicorn eri.api.main:app`, then open <http://127.0.0.1:8000/app>.
3. Sign in with a reviewer key from `ERI_REVIEWER_KEYS`.

**Guest access** lets anyone try the tool without a key. It needs `ERI_GUESTS=1` *and* the sample archive
(`python -m eri.demo`); on any other archive it stays off. A guest is a random name in the session cookie: no
account, email or profile. Guests see only their own checks and nobody else sees theirs, reviewers included.
Decisions on the sample archive are practice: nothing is added to it. A guest's photos, texts and reports are
deleted after 24 hours, or at once when they sign out. Only a smaller copy of a guest's
photo is kept, without the file's hidden details such as the place it was taken.

| Page | What it does |
|---|---|
| Check | Send a photo (choose, drop, paste or take one) or a caption or claim |
| Report | Label, summary, archive size and date, and the note; your copy and the archive image side by side with numbered matched points (point 2 on one is point 2 on the other); each signal on its own; Confirm or "None of these match" for the reviewer who sent the item; the other candidates, where any strong or possible one can be opened and confirmed instead |
| Reports | Every check by the team, newest first, filtered by decision status |
| Account | Who is signed in, and sign out |

How it is built: Jinja templates in `eri/web/templates`, one CSS file and one small script in
`eri/web/static`; no framework, no build step, no CDN. Pages work without JavaScript; the script adds drag
and drop, paste, previews and the matched-points overlay. The pages call the same functions as the API
(`submit_image`, `submit_claim`, `record_decision`), so the decision rules, the learn step and the audit log
are identical. Sign-in sets a signed, HttpOnly, SameSite=Strict cookie holding only the reviewer name (12-hour
expiry); every form carries a CSRF token; `/app` responses send a strict Content-Security-Policy,
`Referrer-Policy: no-referrer` and `X-Frame-Options: DENY`. A submitted image is served only to the reviewer
who sent it and only until the 24-hour deletion; archive images are shown only as 320 px thumbnails.
The interface shares the landing page's look (Be Vietnam Pro, self-hosted under the SIL Open Font License;
indigo and highlighter yellow).

The public landing page is at `/` (English or Pidgin). It explains the tool, links to sign-in and has a small demo:
a simplified matcher that runs in the visitor's browser on six photos from Nigeria, with made-up captions, dates and
records. The photos, crops and credits are listed in `eri/web/landing.py`; if one can't load, a drawn scene takes its place.
It is not the matcher in `eri/matcher`, uploads nothing and reads nothing from the archive. Altered demo
pictures are stamped TEST SAMPLE. The published cases on the page come from `docs/PROBLEM_STATEMENT.md`.

**Take photo** asks for the camera and shows a live view; one press turns the frame into the photo to check. No
sound is requested, nothing is sent until "Search the archive", and the camera goes off when the view closes.
Browsers allow this only on `https://` or `localhost`. On a phone over plain `http://`, the button opens the
phone's own camera app instead.

**Language:** the globe at the top right of every page switches between English and Pidgin. For a signed-in
reviewer it is saved to the account (and sets the Telegram bot's replies); for a visitor it is a cookie,
`eri_lang`, holding only `en` or `pcm`.

**Light or dark:** pages follow the device's setting until the reviewer uses the sun/moon button at the top of the
Check page. The choice applies to every `/app` page and is kept in a cookie, `eri_theme`. The landing page is
always light.

Set `ERI_PUBLIC_URL` (for example `http://127.0.0.1:8000`) so Telegram replies link to the report here.

## Deployment

Both public sites run the same configuration: the sample archive, guest access only, no reviewer keys and no
Telegram bot. The fact-check archive is never deployed.

**Azure App Service** (the organisers' Rise Networks environment, South Africa North, Linux, Python 3.11, Basic B1)

| Setting | Value |
|---|---|
| App settings | `ERI_ARCHIVE=data/demo/archive`, `ERI_UPLOADS=data/demo/uploads`, `ERI_GUESTS=1`, `ERI_SESSION_SECRET=<random>`, `OPENCV_IO_MAX_IMAGE_PIXELS=64000000`, `ERI_CV_THREADS=1`, `ERI_EMBED_VARIANT=int8`, `SCM_DO_BUILD_DURING_DEPLOYMENT=true` |
| Startup command | `python -m eri.claims download \|\| true && python -m eri.demo build && uvicorn eri.api.main:app --host 0.0.0.0 --port 8000 --workers 1 --proxy-headers --forwarded-allow-ips='*' --no-access-log` |
| Health check | `/healthz` |
| Source | External Git, `main` of this repository. Deploys are manual (**Sync** in Deployment Center), so the judged site changes only when the team chooses |

**Meaning matching on Azure.** `ERI_EMBED_VARIANT=int8` and the download in the startup command give the site the
language model's 8-bit export (about 120 MB, `onnx/model_quint8_avx2.onnx`, same pinned revision), so captions are
matched by meaning as well as wording. The first start after a deploy downloads it from Hugging Face; later starts
find it on disk. If the download fails, the site still starts and matches by wording only, and each report says
which method it used. After changing these settings, check a Pidgin rewording on the live site and the memory in
the Azure portal (Metrics, Memory working set). Keep parentheses out of the startup command: Azure's start script
fails on them (`Syntax error: "(" unexpected`) and the site never starts. The first claim check after a restart takes
about 10 seconds while the known claims are embedded; later ones take about 1.5 seconds (checked 30 Dec 2026).

**Render** (backup): `render.yaml` defines the service. In Render choose **New > Blueprint**, select this repository
and deploy; later merges go live once CI passes. The free plan sleeps after 15 minutes without visitors. Limits and
other details are in [Public site limits](#public-site-limits).

## Public site limits

- **Everything guests send is lost** when the site restarts or sleeps. That is fine here: it is deleted anyway.
- **Limits** (`eri/api/main.py`): 12 checks a minute per guest, 120 a minute and 200 an hour per address, 600 an hour in total; 60 new
  guests per address in 10 minutes; 10 wrong keys per address in 10 minutes; 8 photos in line, searched one at a time.
  Photos: 15 MB, and 64 megapixels for JPEG or 25 for PNG and WebP. The counts are in memory, so run one worker.

## Tech stack

| Layer | Technology |
|---|---|
| Matching | Python, OpenCV (ORB, RANSAC, FLANN LSH, pHash and dHash fingerprints), NumPy, scikit-learn, ONNX Runtime |
| Service | FastAPI, SQLite (reports, decisions, audit log), Jinja2 templates |
| Front end | Plain HTML and CSS; app pages use about 10 KB of JavaScript and work without it; self-hosted Be Vietnam Pro font |
| Channels | Web app; Telegram bot over the Bot API (`httpx`, long polling) |
| Quality | pytest (offline, synthetic and openly licensed images only), ruff, GitHub Actions CI |
| Hosting | Azure App Service (Linux, Python 3.11) and Render |

## Repository layout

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
