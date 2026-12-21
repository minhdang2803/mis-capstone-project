"""Offline tests for the second-reviewer sample (scripts/make_review_sample.py, scripts/score_review.py)."""
import csv
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import make_review_sample as mk  # noqa: E402


def scenarios():
    with open(os.path.join(ROOT, "data", "scenarios_v2.json"), encoding="utf-8") as f:
        return json.load(f)


def test_draw_is_reproducible_has_the_right_size_and_covers_strata():
    a, b = mk.draw(scenarios(), 12, 1), mk.draw(scenarios(), 12, 1)
    assert [s["id"] for s in a] == [s["id"] for s in b] and len(a) == 12 == len({s["id"] for s in a})
    assert {mk.strata(s) for s in a} == {"1", "2", "3+"}
    assert [s["id"] for s in mk.draw(scenarios(), 12, 2)] != [s["id"] for s in a]


def run(args):
    return subprocess.run([sys.executable] + args, capture_output=True, text=True, cwd=ROOT)


def test_sheets_are_written_once_and_scored(tmp_path):
    prefix = str(tmp_path / "rev")
    assert run([os.path.join(ROOT, "scripts", "make_review_sample.py"), "--n", "6", "--out-prefix", prefix]).returncode == 0
    again = run([os.path.join(ROOT, "scripts", "make_review_sample.py"), "--n", "6", "--out-prefix", prefix])
    assert again.returncode != 0 and "already exists" in (again.stderr + again.stdout)
    with open(f"{prefix}_ANSWER_KEY_author_only.csv", encoding="utf-8-sig", newline="") as f:
        key = list(csv.reader(f))[1:]
    # a reviewer who finds every street except one, and adds one the author does not have
    path = f"{prefix}_step1_blind.csv"
    with open(path, encoding="utf-8-sig", newline="") as f:
        sheet = list(csv.reader(f))
    for row in sheet[1:]:
        streets = dict((k[0], k[2].split("|")) for k in key)[row[0]]
        row[3] = ", ".join(streets)
    sheet[1][3] += ", Đường Lạ"
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(sheet)
    out = run([os.path.join(ROOT, "scripts", "score_review.py"), "--prefix", prefix])
    assert out.returncode == 0 and "recall of the author's streets: " in out.stdout
    assert "100%" in out.stdout.split("precision")[0]          # every author street was found
    assert "precision of the reviewer's streets" in out.stdout and "no data" in out.stdout  # step 2 still empty


def test_blind_sheet_does_not_leak_the_answer(tmp_path):
    """The blind sheet must not carry origin/destination (they were named after the hazard streets) nor any author street."""
    prefix = str(tmp_path / "rev")
    assert run([os.path.join(ROOT, "scripts", "make_review_sample.py"), "--n", "12", "--out-prefix", prefix]).returncode == 0
    with open(f"{prefix}_step1_blind.csv", encoding="utf-8-sig", newline="") as f:
        sheet = list(csv.reader(f))
    assert [h.lower() for h in sheet[0] if h.lower() in ("origin", "destination")] == []
    assert len(sheet[0]) == 5
    with open(f"{prefix}_ANSWER_KEY_author_only.csv", encoding="utf-8-sig", newline="") as f:
        key = {r[0]: r[2].split("|") for r in list(csv.reader(f))[1:]}
    for row in sheet[1:]:
        text = " ".join(row[:2] + row[3:])          # every cell except the article excerpt itself
        for street in key[row[0]]:
            assert street not in text


def test_fold_keeps_surname_duong():
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import score_review
    assert score_review.fold("Dương Đình Hội") == "duong dinh hoi"
    assert score_review.fold("Đường Dương Văn Cam") == "duong van cam"
    assert score_review.fold("tuyến đường Quốc Hương") == "quoc huong"
    assert score_review.fold("Đường Nguyễn Hữu Cảnh") == "nguyen huu canh"


def test_fold_accepts_decomposed_unicode():
    """The same name typed as NFD (separate accent marks) must fold like the NFC form the answer key uses."""
    import unicodedata
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import score_review
    for name in ("Đường Nguyễn Hữu Cảnh", "tuyến đường Quốc Hương", "Dương Đình Hội"):
        assert score_review.fold(unicodedata.normalize("NFD", name)) == score_review.fold(name)
    assert score_review.fold(unicodedata.normalize("NFD", "Đường Nguyễn Hữu Cảnh")) == "nguyen huu canh"


def _filled_prefix(tmp_path):
    prefix = str(tmp_path / "rev")
    assert run([os.path.join(ROOT, "scripts", "make_review_sample.py"), "--n", "6", "--out-prefix", prefix]).returncode == 0
    with open(f"{prefix}_ANSWER_KEY_author_only.csv", encoding="utf-8-sig", newline="") as f:
        key = {r[0]: r[2].split("|") for r in list(csv.reader(f))[1:]}
    return prefix, key


def test_vietnamese_answers_semicolon_csv_and_re_saved_ids_are_scored(tmp_path):
    """The printed form asks for 'đúng/sai/chưa rõ' and 'có/không/chưa rõ'; Excel under a Vietnamese locale saves
    with ';' and may turn 42 into 42.0. None of that may change the score."""
    prefix, key = _filled_prefix(tmp_path)
    with open(f"{prefix}_step1_blind.csv", encoding="utf-8-sig", newline="") as f:
        step1 = list(csv.reader(f))
    for row in step1[1:]:
        row[0] = row[0] + ".0"
        row[3] = " và ".join("đường " + s for s in key[row[0][:-2]])
    with open(f"{prefix}_step1_blind.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f, delimiter=";").writerows(step1)
    with open(f"{prefix}_step2_verify.csv", encoding="utf-8-sig", newline="") as f:
        step2 = list(csv.reader(f))
    answers = [("Đúng", "Có"), ("sai", "không"), ("Chưa rõ", "có"), ("dung", "co")]
    for i, row in enumerate(step2[1:]):
        row[6], row[7] = answers[i % len(answers)]
    step2[1][6] = "hơi đúng"                      # a word the scorer does not know
    with open(f"{prefix}_step2_verify.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(step2)
    out = run([os.path.join(ROOT, "scripts", "score_review.py"), "--prefix", prefix])
    assert out.returncode == 0, out.stderr
    step1_text, step2_text = out.stdout.split("Step 2")
    assert "recall of the author's streets: " in step1_text and "= 100%" in step1_text.split("precision")[0]
    assert "= 100%" in step1_text.split("precision")[1]
    n = len(step2) - 1
    rights = sum(1 for i in range(1, n) if answers[i % 4][0] in ("Đúng", "dung"))   # row 0 is not counted
    assert f"marked right: {rights}/{n - 1}" in step2_text
    assert "NOT COUNTED" in step2_text and "hơi đúng" in step2_text


def test_non_utf8_sheet_stops_with_a_message(tmp_path):
    prefix, _ = _filled_prefix(tmp_path)
    with open(f"{prefix}_step1_blind.csv", "wb") as f:
        f.write("scenario_id,link,excerpt,STEP 1: x,notes\n1,,,Ph\xe1m,\n".encode("latin-1"))
    out = run([os.path.join(ROOT, "scripts", "score_review.py"), "--prefix", prefix])
    assert out.returncode != 0 and "CSV UTF-8" in (out.stderr + out.stdout)


def test_an_existing_answer_key_stops_before_any_sheet_is_written(tmp_path):
    prefix = str(tmp_path / "rev")
    open(f"{prefix}_ANSWER_KEY_author_only.csv", "w").close()
    out = run([os.path.join(ROOT, "scripts", "make_review_sample.py"), "--n", "6", "--out-prefix", prefix])
    assert out.returncode != 0 and "already exists" in (out.stderr + out.stdout)
    assert not os.path.exists(f"{prefix}_step1_blind.csv") and not os.path.exists(f"{prefix}_step2_verify.csv")
