import json

import cv2
import numpy as np
import pytest

from eri.matcher.archive import Archive
from eri.matcher.features import load_image
from eri.matcher.hashing import dhash, hamming, phash
from eri.matcher.match import match
from eval.degrade import DEGRADATIONS, degrade
from eval.run_eval import evaluate

from .synthetic import make_dataset, scene


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    root = tmp_path_factory.mktemp("data")
    manifest, images, negs = make_dataset(root)
    arch = Archive(root / "archive")
    arch.build_from_manifest(manifest, images, verbose=False)
    return arch, images, negs


def test_hashes_stable_under_jpeg():
    img = scene(1)
    _, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 40])
    jpg = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    assert hamming(phash(img), phash(jpg)) <= 8
    assert hamming(dhash(img), dhash(jpg)) <= 8


def test_boilerplate_found(built):
    arch, _, _ = built
    assert len(arch.boilerplate) > 0, "shared logo should be detected as boilerplate"


@pytest.mark.parametrize("name", list(DEGRADATIONS))
def test_each_degradation_matches_original(built, name):
    arch, images, _ = built
    target = arch.items()[3]
    rep = match(arch, degrade(load_image(images / target.meta["file"]), name))
    assert rep["label"] != "not_found", rep["summary"]
    assert rep["candidates"][0]["item_id"] == target.id


def test_negatives_never_strong(built):
    # Look-alike content can land in the 'possible' band (that is what human review is for),
    # but an unrelated image must never be a strong match.
    arch, _, negs = built
    for p in negs.iterdir():
        rep = match(arch, load_image(p))
        assert rep["label"] != "strong", (p.name, rep["candidates"][:1])


def test_report_has_no_verdict_language(built):
    arch, images, _ = built
    rep = match(arch, load_image(images / "a000.png"))
    text = (rep["summary"] + " " + rep["note"]).lower()
    for word in ("fake", "false", "fraud", "genuine", "verified"):
        assert word not in text
    assert rep["note"] == "This tool reports evidence. A person decides."


def test_reviewer_verdict_never_reaches_report(built):
    arch, images, _ = built
    arch.db.execute("UPDATE items SET verdict='False' WHERE file='a000.png'")
    arch._items = None
    try:
        rep = match(arch, load_image(images / "a000.png"))
        assert rep["label"] == "strong"
        for c in rep["candidates"]:
            assert "verdict" not in c["meta"]
        assert "False" not in json.dumps(rep)
    finally:
        arch.db.execute("UPDATE items SET verdict=NULL")
        arch._items = None


def test_outlet_verdict_labels_stripped_from_report(built):
    """Outlet headlines often start with their verdict ('False!', 'FACT-CHECK:'). Reports never show it."""
    arch, images, _ = built
    arch.db.execute("UPDATE items SET title='False! Old photo of a rally', description='FACT CHECK: Old photo,"
                    " misleading' WHERE file='a000.png'")
    arch._items = None
    try:
        rep = match(arch, load_image(images / "a000.png"))
        top = rep["candidates"][0]["meta"]
        assert top["title"] == "Old photo of a rally" and top["description"] == "Old photo"
        assert "False" not in json.dumps(rep) and "misleading" not in json.dumps(rep)
    finally:
        arch.db.execute("UPDATE items SET title='Synthetic fact-check 0', description='test' WHERE file='a000.png'")
        arch._items = None


def test_eval_sample_is_seeded_and_sized(built):
    arch, images, _ = built
    a = evaluate(arch, images, None, sample=3, seed=1)
    per_slice = {k: v for k, v in a["degradations"].items() if k != "all"}
    assert a["evaluated_items"] == 3 and all(v["n"] == 3 for v in per_slice.values())
    assert a["degradations"]["all"]["n"] == 3 * len(per_slice)
    b = evaluate(arch, images, None, sample=3, seed=1)
    a.pop("seconds_per_query"), b.pop("seconds_per_query")
    assert a == b


def test_eval_runs(built):
    arch, images, negs = built
    res = evaluate(arch, images, negs, limit=3)
    assert res["degradations"]["jpeg35"]["recall@1"] == 1.0
    assert res["negatives"]["false_strong_rate"] == 0.0
    assert res["seconds_per_query"]["queries"] == 3 * len(DEGRADATIONS) + res["negatives"]["n"]


def test_eval_negatives_skip_near_copies_and_read_subfolders(built, tmp_path):
    arch, images, _ = built
    (tmp_path / "outlet").mkdir()
    cv2.imwrite(str(tmp_path / "outlet" / "copy.jpg"), load_image(images / arch.items()[0].meta["file"]))
    cv2.imwrite(str(tmp_path / "outlet" / "other.png"), scene(4242))
    res = evaluate(arch, images, tmp_path, limit=1)["negatives"]
    assert res["n"] == 1 and res["excluded_near_copies"] == 1
    assert set(res["matched_signals"]) == set(res["matched"])


# ---------- descriptor-vote shortlist (large archives) ----------
@pytest.fixture
def force_shortlist(monkeypatch):
    import eri.matcher.match as m
    monkeypatch.setattr(m, "SHORTLIST_FROM", 0)
    monkeypatch.setattr(m, "SHORTLIST", 2)
    monkeypatch.setattr(m, "HASH_KEEP", 1)


@pytest.mark.parametrize("name", list(DEGRADATIONS))
def test_shortlist_keeps_the_original(built, force_shortlist, name):
    arch, images, _ = built
    target = arch.items()[5]
    rep = match(arch, degrade(load_image(images / target.meta["file"]), name))
    assert rep["label"] != "not_found" and rep["candidates"][0]["item_id"] == target.id
    assert rep["archive_size"] == len(arch)          # report still counts the whole archive


def test_shortlist_negatives_never_strong(built, force_shortlist):
    arch, _, negs = built
    for p in negs.iterdir():
        assert match(arch, load_image(p))["label"] != "strong", p.name


def test_descriptor_votes_rank_the_source_first_and_refresh_on_add(tmp_path):
    from eri.matcher.features import normalise, orb_features
    manifest, images, _ = make_dataset(tmp_path, n_archive=6, n_neg=0)
    arch = Archive(tmp_path / "archive")
    arch.build_from_manifest(manifest, images, verbose=False)
    _, des = orb_features(normalise(degrade(scene(2), "crop70")))
    votes = arch.descriptor_votes(des, k=3, max_dist=64)
    assert max(votes, key=votes.get) == arch.items()[2].id
    new_id = arch.add_item(scene(77), {"title": "added later"}, reviewer="test")
    _, des = orb_features(normalise(scene(77)))
    votes = arch.descriptor_votes(des, k=3, max_dist=64)
    assert max(votes, key=votes.get) == new_id
    assert arch.descriptor_votes(des[:0], k=3, max_dist=64) == {}


def _chat_screenshot(top_scene, bottom_scene):
    """A busy screenshot (chat or feed) with two small panels from one photo at different places and scales.
    The busy background takes most of the query's features, so the whole image does not match; a part does
    (real case: P15 in the real pairs test)."""
    bg = np.vstack([np.hstack([scene(9000 + i * 2 + j) for j in range(2)]) for i in range(2)])
    canvas = cv2.resize(bg, (720, 980))
    top = cv2.resize(top_scene[:300], (360, 168))
    bottom = cv2.resize(bottom_scene[180:], (320, 150))
    canvas[60:228, 40:400] = top
    canvas[500:650, 300:620] = bottom
    return canvas


@pytest.fixture
def part_search(monkeypatch):
    import eri.matcher.match as m
    monkeypatch.setattr(m, "PART_SEARCH", True)


def test_part_search_is_off_by_default():
    import os

    import eri.matcher.match as m
    if os.environ.get("ERI_PART_SEARCH") != "1":
        assert m.PART_SEARCH is False


def test_part_search_finds_a_photo_inside_a_two_panel_screenshot(built, part_search):
    arch, _, _ = built
    shot = _chat_screenshot(scene(3), scene(3))
    rep = match(arch, shot, top=5)
    best = rep["candidates"][0]
    assert rep["label"] == "strong"
    assert best["meta"]["file"] == "a003.png"
    assert best["part"] is not None        # found through a part, not the whole screenshot
    x0, y0, x1, y1 = best["part"]          # its points lie inside that part of the screenshot
    assert all(x0 <= qx <= x1 and y0 <= qy <= y1 for qx, qy, _, _ in best["points"])


def test_whole_screenshot_alone_does_not_match(built):
    """Guards the test above, and is the default: without part search this screenshot is not strong."""
    arch, _, _ = built
    assert match(arch, _chat_screenshot(scene(3), scene(3)), top=5)["label"] != "strong"


def test_part_search_not_used_when_the_whole_image_matches(built, part_search):
    arch, images, _ = built
    rep = match(arch, load_image(images / "a005.png"), top=5)
    assert rep["label"] == "strong" and rep["candidates"][0]["part"] is None


def test_part_search_never_strong_on_unrelated_screenshots(built, part_search):
    arch, _, _ = built
    for seed in range(4):
        shot = _chat_screenshot(scene(2000 + seed), scene(3000 + seed))
        rep = match(arch, shot, top=5)
        assert rep["label"] != "strong", seed
