"""Download the images of the fact-checks listed for the real pairs test, so a person can pick the viral copy
and the original from each one.

    python -m eval.fetch_realpairs                      # reads eval/realpairs_candidates.csv
    python -m eval.fetch_realpairs --only P03 P07

For every row it fetches the fact-check page (fact_check_url) with the collector's polite client (robots.txt,
2-3 s between requests, research user agent, INEC/IReV blocked) and saves the article's body images and its
featured image into <out>/raw/<pair_id>/, with index.csv listing each image's order, caption (the figure
caption, else the alt text), size and source URL. Logos, icons, share buttons and ads are skipped as in the
collector. Only the pages on the list are contacted; images are fetched from the URLs those pages give.

Choosing which image is the viral copy and which is the original stays with a person: see
docs/EVALUATION_REPORT.md (Reproducibility). Everything is written under data/, which is gitignored: copies of
outlets' images are never committed (AGENTS.md rule 10).
"""
from __future__ import annotations

import argparse
import csv
import html as htmllib
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import cv2
import numpy as np
from bs4 import BeautifulSoup

from eri.collect.http import BlockedHost, Disallowed, FetchError, PoliteClient
from eri.collect.sources import _best_src, body_images, featured_from_post, find_body, usable_image_url

CANDIDATES = Path(__file__).parent / "realpairs_candidates.csv"
EXT = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


def _caption(img) -> str:
    fig = img.find_parent("figure")
    cap = fig.find("figcaption") if fig else None
    text = cap.get_text(" ", strip=True) if cap else (img.get("alt") or "")
    return " ".join(text.split())[:200]


def page_images(page_html: str, page_url: str) -> list[tuple[str, str]]:
    """[(image URL, caption)] in article order: body images first, then the featured (og:image) image if it
    is not already among them."""
    soup = BeautifulSoup(page_html, "html.parser")
    og = soup.find("meta", property="og:image")
    body = find_body(soup)
    allowed = body_images(body, page_url)          # also removes junk blocks from `body`
    out: list[tuple[str, str]] = []
    for img in body.find_all("img"):
        src = _best_src(img)
        url = urljoin(page_url, htmllib.unescape(src)) if src else None
        if url in allowed and url not in [u for u, _ in out]:
            out.append((url, _caption(img)))
    if og and og.get("content"):
        url = urljoin(page_url, og["content"])
        if usable_image_url(url) and url not in [u for u, _ in out]:
            out.append((url, "featured image (og:image)"))
    return out


def wordpress_images(client: PoliteClient, page_url: str) -> list[tuple[str, str]]:
    """Fallback for pages whose HTML hides the article images (some themes load them by script): the post's
    content from the site's public WordPress API, found by the page's slug, as the collector reads it."""
    parts = urlsplit(page_url)
    slug = parts.path.rstrip("/").rsplit("/", 1)[-1]
    if not slug:
        return []
    api = (f"{parts.scheme}://{parts.netloc}/wp-json/wp/v2/posts?slug={slug}"
           "&_fields=content,featured_media,jetpack_featured_media_url,yoast_head_json")
    try:
        posts, _ = client.get_json(api)
    except (BlockedHost, Disallowed, FetchError):
        return []
    if not isinstance(posts, list) or not posts:
        return []
    post = posts[0]
    featured = featured_from_post(post)
    og = f'<meta property="og:image" content="{htmllib.escape(featured)}">' if featured else ""
    content = (post.get("content") or {}).get("rendered", "")
    return page_images(f"<html><head>{og}</head><body><div class=\"entry-content\">{content}</div></body></html>",
                       page_url)


def _size(data: bytes) -> tuple[int, int] | None:
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    return (img.shape[1], img.shape[0]) if img is not None else None


def fetch_pair(client: PoliteClient, row: dict, out_dir: Path) -> dict:
    """Fetch one fact-check's images into out_dir. Returns a short status for the summary."""
    pid, url = row["pair_id"], (row.get("fact_check_url") or "").strip()
    if not url:
        return {"pair_id": pid, "status": "no fact_check_url", "saved": 0}
    try:
        r = client.get(url)
    except (BlockedHost, Disallowed, FetchError) as e:
        return {"pair_id": pid, "status": f"skipped: {e}", "saved": 0}
    if r.status_code != 200 or "html" not in r.headers.get("content-type", ""):
        return {"pair_id": pid, "status": f"page HTTP {r.status_code}", "saved": 0}
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, saved = [], 0
    images = page_images(r.text, str(r.url))
    if not images:
        images = wordpress_images(client, str(r.url))
    for n, (img_url, caption) in enumerate(images, 1):
        try:
            ir = client.get(img_url)
        except (BlockedHost, Disallowed, FetchError) as e:
            rows.append([n, "", caption, "", "", img_url, f"skipped: {e}"])
            continue
        ext = EXT.get(ir.headers.get("content-type", "").split(";")[0].strip())
        size = _size(ir.content) if ir.status_code == 200 and ext else None
        if not size:
            rows.append([n, "", caption, "", "", img_url, f"not an image (HTTP {ir.status_code})"])
            continue
        name = f"{n:02}{ext}"
        (out_dir / name).write_bytes(ir.content)
        saved += 1
        rows.append([n, name, caption, size[0], size[1], img_url, ""])
    with open(out_dir / "index.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["n", "file", "caption", "width", "height", "image_url", "note"])
        wr.writerows(rows)
    (out_dir / "SOURCE.txt").write_text(f"{pid}\n{url}\n{row.get('original_source', '')}\n", encoding="utf-8")
    return {"pair_id": pid, "status": "ok" if saved else "no images found", "saved": saved}


def run(candidates: Path, out: Path, only: list[str] | None = None, client: PoliteClient | None = None) -> list[dict]:
    with open(candidates, newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if not only or r["pair_id"] in only]
    own = client is None
    client = client or PoliteClient()
    try:
        results = []
        for row in rows:
            res = fetch_pair(client, row, out / "raw" / row["pair_id"])
            print(f"{res['pair_id']}: {res['status']}, {res['saved']} image(s) "
                  f"({urlsplit(row.get('fact_check_url', '')).hostname or '-'})")
            results.append(res)
        return results
    finally:
        if own:
            client.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--candidates", default=str(CANDIDATES))
    ap.add_argument("--out", default="data/realpairs", help="images go to <out>/raw/<pair_id>/")
    ap.add_argument("--only", nargs="*", help="pair ids to fetch, e.g. P03 P07")
    a = ap.parse_args(argv)
    res = run(Path(a.candidates), Path(a.out), a.only)
    print(f"\n{sum(r['saved'] for r in res)} images from {sum(r['saved'] > 0 for r in res)} of {len(res)} "
          f"fact-checks in {Path(a.out) / 'raw'}. Next: pick the viral copy and the original from each folder.")


if __name__ == "__main__":
    main()
