"""eval/fetch_realpairs.py, offline: a fake fact-check site behind httpx.MockTransport, synthetic images."""
import csv

import cv2
import httpx

from eri.collect.http import PoliteClient
from eval.fetch_realpairs import page_images, run

from .synthetic import scene

PAGE = """<html><head><meta property="og:image" content="https://fc.example/up/featured.jpg"></head><body>
<header><img src="https://fc.example/up/site-logo.png"></header>
<div class="entry-content">
  <p>Claim: an old photo was shared as new.</p>
  <figure><img src="/up/viral.jpg" alt="ignored alt"><figcaption>Screenshot of the viral post</figcaption></figure>
  <img src="https://fc.example/up/original.png" alt="The original, published in 2019">
  <div class="share-buttons"><img src="https://fc.example/up/whatsapp.png"></div>
  <img src="https://fc.example/up/tiny.jpg" width="40" height="40">
</div></body></html>"""


def _jpg(seed):
    return cv2.imencode(".jpg", scene(seed))[1].tobytes()


class Site:
    def __init__(self):
        self.calls = []

    def __call__(self, request):
        self.calls.append(str(request.url))
        p = request.url.path
        if p == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        if p == "/fc/old-photo/":
            return httpx.Response(200, text=PAGE, headers={"content-type": "text/html"})
        if p == "/up/viral.jpg":
            return httpx.Response(200, content=_jpg(1), headers={"content-type": "image/jpeg"})
        if p == "/up/original.png":
            return httpx.Response(200, content=cv2.imencode(".png", scene(2))[1].tobytes(),
                                  headers={"content-type": "image/png"})
        if p == "/fc/script-theme/":
            bare = "<html><body><div class='entry-content'><p>No images here</p></div></body></html>"
            return httpx.Response(200, text=bare, headers={"content-type": "text/html"})
        if p == "/wp-json/wp/v2/posts" and request.url.params.get("slug") == "script-theme":
            rendered = ('<figure><img src="https://fc.example/up/viral.jpg">'
                        "<figcaption>The viral post</figcaption></figure>")
            return httpx.Response(200, json=[{"content": {"rendered": rendered},
                                              "jetpack_featured_media_url": "https://fc.example/up/original.png"}])
        if p == "/up/featured.jpg":
            return httpx.Response(200, text="<html>gone</html>", headers={"content-type": "text/html"})
        return httpx.Response(404)


def test_page_images_keeps_article_images_with_captions():
    imgs = page_images(PAGE, "https://fc.example/fc/old-photo/")
    assert imgs == [("https://fc.example/up/viral.jpg", "Screenshot of the viral post"),
                    ("https://fc.example/up/original.png", "The original, published in 2019"),
                    ("https://fc.example/up/featured.jpg", "featured image (og:image)")]


def test_run_saves_images_and_index_per_pair(tmp_path):
    cands = tmp_path / "c.csv"
    with open(cands, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["pair_id", "fact_check_url", "original_source"])
        wr.writerow(["P01", "https://fc.example/fc/old-photo/", "Somewhere, 2019"])
        wr.writerow(["P02", "https://inec.gov.ng/results", ""])
        wr.writerow(["P03", "", ""])
    site = Site()
    client = PoliteClient(transport=httpx.MockTransport(site), sleep=lambda s: None)
    res = run(cands, tmp_path / "out", client=client)
    assert [r["saved"] for r in res] == [2, 0, 0]
    assert res[1]["status"].startswith("skipped") and not any("inec" in c for c in site.calls)
    d = tmp_path / "out/raw/P01"
    assert sorted(p.name for p in d.iterdir()) == ["01.jpg", "02.png", "SOURCE.txt", "index.csv"]
    with open(d / "index.csv") as fh:
        rows = list(csv.DictReader(fh))
    assert rows[0]["caption"] == "Screenshot of the viral post" and rows[0]["width"] == "640"
    assert rows[2]["file"] == "" and rows[2]["note"].startswith("not an image")


def test_only_limits_the_pairs(tmp_path):
    cands = tmp_path / "c.csv"
    cands.write_text("pair_id,fact_check_url,original_source\nP01,https://fc.example/fc/old-photo/,x\n"
                     "P02,https://fc.example/fc/old-photo/,y\n")
    site = Site()
    run(cands, tmp_path / "out", only=["P02"],
        client=PoliteClient(transport=httpx.MockTransport(site), sleep=lambda s: None))
    assert (tmp_path / "out/raw/P02/index.csv").is_file() and not (tmp_path / "out/raw/P01").exists()


def test_pages_without_html_images_fall_back_to_the_wordpress_api(tmp_path):
    cands = tmp_path / "c.csv"
    cands.write_text("pair_id,fact_check_url,original_source\nP05,https://fc.example/fc/script-theme/,x\n")
    site = Site()
    res = run(cands, tmp_path / "out", client=PoliteClient(transport=httpx.MockTransport(site), sleep=lambda s: None))
    assert res[0]["saved"] == 2
    with open(tmp_path / "out/raw/P05/index.csv") as fh:
        rows = list(csv.DictReader(fh))
    assert [r["caption"] for r in rows] == ["The viral post", "featured image (og:image)"]
