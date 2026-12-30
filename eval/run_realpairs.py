"""Real pairs test: viral copies from published fact-checks against the originals the fact-checkers named.

    python -m eval.run_realpairs --root data/realpairs

The synthetic evaluation (`run_eval.py`) degrades archive images itself. This test uses copies that really
circulated: the screenshot or post a fact-check shows, checked against the photo the fact-checker traced it to.

Folder layout under --root (keep it under data/, which is gitignored: copies of outlets' images are never
committed, AGENTS.md rule 10):

    pairs.csv            one row per viral copy (columns below)
    queries/             the viral copies
    originals/           the originals the fact-checks named; several pairs may share one
    distractors/         optional: unrelated images (other fact-checks) that join the archive, so the original
                         has to beat them; subfolders are included

pairs.csv columns:
    pair_id          short id, e.g. P01
    query            file name in queries/
    original         file name in originals/; when the copy holds several originals (a post with a grid of
                     photos), list each, separated by |, and the pair counts as found if any of them ranks first
    kind             recycled (an old photo with a new claim) or edited (a doctored copy of an original)
    outlet           the fact-checker, e.g. Dubawa
    fact_check_url   the fact-check article
    original_source  where the original was published, as the fact-check says
    lens_found       yes / no / blank: whether Google Lens found the original from the same viral copy,
                     checked by hand; blank means not checked
    notes            free text

For each pair the archive (originals + distractors, built once in a temporary folder) is searched exactly as
the review screen searches it, and the original's rank and signals are recorded. Recall@1 counts the original
as the top candidate with a `strong` or `possible` label, the same rule as run_eval.py.
"""
from __future__ import annotations

import argparse
import csv
import json
import tempfile
import time
from collections import Counter
from pathlib import Path

from eri.matcher.archive import Archive
from eri.matcher.features import load_image
from eri.matcher.match import match

from .run_eval import IMG_EXT, wilson

COLUMNS = ("pair_id", "query", "original", "kind", "outlet", "fact_check_url", "original_source",
           "lens_found", "notes")
KINDS = ("recycled", "edited")


def read_pairs(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    missing = [c for c in ("pair_id", "query", "original", "kind") if rows and c not in rows[0]]
    if missing:
        raise ValueError(f"{path}: missing column(s) {', '.join(missing)}")
    for r in rows:
        r["kind"] = (r.get("kind") or "").strip().lower()
        if r["kind"] not in KINDS:
            raise ValueError(f"{path}: pair {r.get('pair_id')}: kind must be one of {', '.join(KINDS)}")
        r["lens_found"] = (r.get("lens_found") or "").strip().lower()
        if r["lens_found"] not in ("", "yes", "no"):
            raise ValueError(f"{path}: pair {r['pair_id']}: lens_found must be yes, no or blank")
    return rows


def originals_of(pair: dict) -> list[str]:
    return [o.strip() for o in pair["original"].split("|") if o.strip()]


def build_archive(root: Path, pairs: list[dict], work: Path) -> Archive:
    """One archive from the originals the pairs name plus every distractor image."""
    images = work / "images"
    images.mkdir(parents=True)
    rows = []
    for name in sorted({o for p in pairs for o in originals_of(p)}):
        src = root / "originals" / name
        if not src.is_file():
            raise FileNotFoundError(f"original not found: {src}")
        (images / f"original__{name}").write_bytes(src.read_bytes())
        rows.append(f"original__{name}")
    dist = root / "distractors"
    if dist.is_dir():
        for p in sorted(dist.rglob("*")):
            if p.suffix.lower() in IMG_EXT:
                name = "distractor__" + "__".join(p.relative_to(dist).parts)
                (images / name).write_bytes(p.read_bytes())
                rows.append(name)
    manifest = work / "manifest.csv"
    with open(manifest, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["file", "source_url", "outlet", "published", "title", "description"])
        for name in rows:
            wr.writerow([name, "", "", "", name, ""])
    archive = Archive(work / "archive")
    archive.build_from_manifest(manifest, images, verbose=False)
    return archive


def run_pair(archive: Archive, root: Path, pair: dict) -> dict:
    src = root / "queries" / pair["query"]
    if not src.is_file():
        raise FileNotFoundError(f"query not found: {src}")
    t = time.perf_counter()
    rep = match(archive, load_image(src), top=5)
    seconds = time.perf_counter() - t
    targets = {f"original__{o}" for o in originals_of(pair)}
    cands = rep["candidates"]
    rank = next((i + 1 for i, c in enumerate(cands) if c["meta"].get("file") in targets), None)
    orig = cands[rank - 1] if rank else None
    top = cands[0] if cands else None
    return {
        "pair_id": pair["pair_id"], "kind": pair["kind"], "outlet": pair.get("outlet", ""),
        "lens_found": pair["lens_found"] or None,
        "top_label": rep["label"],
        "rank": rank,                                     # among the top 5, whatever the label
        "original_label": orig["label"] if orig else None,
        "inliers": orig["inliers"] if orig else None,
        "coverage": orig["spread"] if orig else None,
        "hash_distance": orig["hash_distance"] if orig else None,
        "mirrored": orig["mirrored"] if orig else None,
        "found": rank == 1 and rep["label"] != "not_found",
        "in_top5": rank is not None and orig["label"] != "not_found",
        "wrong_match": rep["label"] != "not_found" and rank != 1,
        "top_other": None if rank == 1 or not top else top["meta"].get("file"),
        "seconds": round(seconds, 3),
    }


def summarise(results: list[dict]) -> dict:
    def rates(rs: list[dict]) -> dict:
        n = len(rs)
        out = {"n": n}
        for key, field in (("recall@1", "found"), ("recall@5", "in_top5"), ("wrong_match", "wrong_match")):
            k = sum(r[field] for r in rs)
            out[key] = k / n if n else None
            out[f"{key}_ci"] = wilson(k, n)
        return out

    summary = {"all": rates(results)}
    for kind in KINDS:
        rs = [r for r in results if r["kind"] == kind]
        if rs:
            summary[kind] = rates(rs)
    checked = [r for r in results if r["lens_found"]]
    summary["vs_google_lens"] = {
        "checked": len(checked),
        **{f"eri_{'found' if e else 'missed'}_lens_{'found' if g == 'yes' else 'missed'}":
           sum(1 for r in checked if r["found"] == e and r["lens_found"] == g)
           for e in (True, False) for g in ("yes", "no")},
    }
    summary["labels"] = dict(Counter(r["original_label"] or "not_in_top5" for r in results))
    return summary


def evaluate(root: Path, pairs_file: Path) -> dict:
    pairs = read_pairs(pairs_file)
    if not pairs:
        raise ValueError(f"{pairs_file}: no pairs")
    with tempfile.TemporaryDirectory() as tmp:
        archive = build_archive(root, pairs, Path(tmp))
        size = len(archive)
        results = [run_pair(archive, root, p) for p in pairs]
    return {"archive_size": size, "originals": len({o for p in pairs for o in originals_of(p)}),
            "results": results, "summary": summarise(results)}


def _pct(x, ci) -> str:
    return "n/a" if x is None else f"{x:.0%} ({ci[0]:.0%}\u2013{ci[1]:.0%})"


def print_report(res: dict) -> None:
    print(f"Archive: {res['archive_size']} items ({res['originals']} originals, the rest distractors).\n")
    print("| Pair | Kind | Outlet | Rank | Label | Matched points | Coverage | Hash distance | Google Lens |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in res["results"]:
        cov = "" if r["coverage"] is None else f"{r['coverage']:.0%}"
        print(f"| {r['pair_id']} | {r['kind']} | {r['outlet']} | {r['rank'] or '—'} | "
              f"{r['original_label'] or 'not in top 5'} | {r['inliers'] if r['inliers'] is not None else ''} | "
              f"{cov} | {r['hash_distance'] if r['hash_distance'] is not None else ''} | {r['lens_found'] or ''} |")
    s = res["summary"]
    print("\n| Slice | n | Recall@1 (95% CI) | Recall@5 | Wrong match |")
    print("|---|---|---|---|---|")
    for key in ("all", *KINDS):
        if key in s:
            v = s[key]
            print(f"| {key} | {v['n']} | {_pct(v['recall@1'], v['recall@1_ci'])} | "
                  f"{_pct(v['recall@5'], v['recall@5_ci'])} | {_pct(v['wrong_match'], v['wrong_match_ci'])} |")
    g = s["vs_google_lens"]
    if g["checked"]:
        print(f"\nGoogle Lens, checked by hand on {g['checked']} pairs: both found {g['eri_found_lens_found']}, "
              f"only Ẹ̀rí {g['eri_found_lens_missed']}, only Lens {g['eri_missed_lens_found']}, "
              f"neither {g['eri_missed_lens_missed']}.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default="data/realpairs", help="folder with pairs.csv, queries/, originals/")
    ap.add_argument("--pairs", help="pairs CSV (default: <root>/pairs.csv)")
    ap.add_argument("--out", help="results JSON (default: <root>/results.json)")
    a = ap.parse_args(argv)
    root = Path(a.root)
    res = evaluate(root, Path(a.pairs) if a.pairs else root / "pairs.csv")
    print_report(res)
    out = Path(a.out) if a.out else root / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2))
    print(f"\nfull results in {out}")


if __name__ == "__main__":
    main()
