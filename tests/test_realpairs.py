"""Real pairs test harness (eval/run_realpairs.py), on synthetic scenes only."""
import csv

import cv2
import pytest

from eval.degrade import degrade
from eval.run_realpairs import evaluate, main, read_pairs

from .synthetic import scene

HEADER = ["pair_id", "query", "original", "kind", "outlet", "fact_check_url", "original_source", "lens_found", "notes"]


def _setup(root, rows):
    for d in ("queries", "originals", "distractors/old"):
        (root / d).mkdir(parents=True, exist_ok=True)
    for i in range(1, 5):
        cv2.imwrite(str(root / "originals" / f"o{i}.png"), scene(i))
    for j in range(6):
        cv2.imwrite(str(root / "distractors/old" / f"d{j}.png"), scene(100 + j))
    cv2.imwrite(str(root / "queries/q1.jpg"), degrade(scene(1), "whatsapp"))          # forwarded copy
    cv2.imwrite(str(root / "queries/q2.jpg"), degrade(scene(2), "mirror"))
    edited = scene(3).copy()
    cv2.rectangle(edited, (300, 200), (420, 320), (0, 0, 255), -1)                    # a doctored patch
    cv2.imwrite(str(root / "queries/q3.jpg"), edited)
    cv2.imwrite(str(root / "queries/q4.jpg"), scene(999))                             # not its original
    with open(root / "pairs.csv", "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(HEADER)
        wr.writerows(rows)


ROWS = [
    ["P01", "q1.jpg", "o1.png", "recycled", "Synthetic", "", "", "yes", ""],
    ["P02", "q2.jpg", "o2.png", "recycled", "Synthetic", "", "", "no", ""],
    ["P03", "q3.jpg", "o3.png", "edited", "Synthetic", "", "", "", ""],
    ["P04", "q4.jpg", "o4.png", "recycled", "Synthetic", "", "", "yes", ""],
]


def test_real_pairs_rank_originals_and_count_misses(tmp_path):
    _setup(tmp_path, ROWS)
    res = evaluate(tmp_path, tmp_path / "pairs.csv")
    assert res["archive_size"] == 10 and res["originals"] == 4
    by = {r["pair_id"]: r for r in res["results"]}
    for pid in ("P01", "P02", "P03"):
        assert by[pid]["rank"] == 1 and by[pid]["found"], pid
    assert by["P02"]["mirrored"] is True
    assert not by["P04"]["found"] and by["P04"]["top_label"] == "not_found" and not by["P04"]["wrong_match"]
    s = res["summary"]
    assert s["all"]["n"] == 4 and s["all"]["recall@1"] == 0.75 and s["edited"]["recall@1"] == 1.0
    assert s["vs_google_lens"] == {"checked": 3, "eri_found_lens_found": 1, "eri_found_lens_missed": 1,
                                   "eri_missed_lens_found": 1, "eri_missed_lens_missed": 0}


def test_cli_writes_results_inside_root(tmp_path, capsys):
    _setup(tmp_path, ROWS[:1])
    main(["--root", str(tmp_path)])
    out = capsys.readouterr().out
    assert "| P01 | recycled | Synthetic | 1 |" in out and (tmp_path / "results.json").is_file()


@pytest.mark.parametrize("bad", [{"kind": "old"}, {"lens_found": "maybe"}])
def test_bad_rows_are_refused(tmp_path, bad):
    row = dict(zip(HEADER, ROWS[0], strict=True), **bad)
    with open(tmp_path / "pairs.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, HEADER)
        wr.writeheader()
        wr.writerow(row)
    with pytest.raises(ValueError):
        read_pairs(tmp_path / "pairs.csv")


def test_a_copy_holding_several_originals_counts_when_any_ranks_first(tmp_path):
    import numpy as np  # a 2x2 post: two originals and two photos not in the archive
    grid = np.vstack([np.hstack([scene(1), scene(2)]), np.hstack([scene(201), scene(202)])])
    _setup(tmp_path, [["P05", "grid.jpg", "o1.png|o2.png", "recycled", "Synthetic", "", "", "", "crops of the post"]])
    cv2.imwrite(str(tmp_path / "queries/grid.jpg"), grid)
    r = evaluate(tmp_path, tmp_path / "pairs.csv")["results"][0]
    assert r["rank"] == 1 and r["found"] and not r["wrong_match"]
