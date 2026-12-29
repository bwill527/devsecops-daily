import json

from progress import (
    load_progress,
    reviewed_topics,
    mark_reviewed,
    save_progress
)


DAY = "2026-12-28"


def test_missing_progress_file(tmp_path):
    path = tmp_path / "progress.json"

    assert load_progress(path) == {}


def test_invalid_json(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text("invalid json", encoding="utf-8")

    assert load_progress(path) == {}


def test_invalid_data_structure(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text("[]", encoding="utf-8")

    assert load_progress(path) == {}


def test_mark_topic_reviewed():
    original = {}

    updated = mark_reviewed(
        original, DAY, "OWASP Top 10"
    )

    assert reviewed_topics(updated, DAY) == {
        "OWASP Top 10"
    }

    assert original == {}


def test_duplicate_review_prevention():
    progress = mark_reviewed(
        {}, DAY, "OWASP Top 10"
    )

    progress = mark_reviewed(
        progress, DAY, "OWASP Top 10"
    )

    assert len(progress[DAY]) == 1


def test_separate_study_days():
    progress = mark_reviewed(
        {}, DAY, "OWASP Top 10"
    )

    progress = mark_reviewed(
        progress, "2026-12-29", "DevSecOps Tools"
    )

    assert reviewed_topics(progress, DAY) == {
        "OWASP Top 10"
    }

    assert reviewed_topics(
        progress, "2026-12-29"
    ) == {"DevSecOps Tools"}


def test_progress_persistence(tmp_path):
    path = tmp_path / "data" / "progress.json"

    progress = mark_reviewed(
        {}, DAY, "DevSecOps Tools"
    )

    save_progress(path, progress)

    assert load_progress(path) == progress


def test_invalid_topics_filtered(tmp_path):
    path = tmp_path / "progress.json"

    path.write_text(
        json.dumps({
            DAY: ["OWASP Top 10", 123, None]
        }),
        encoding="utf-8"
    )

    assert load_progress(path) == {
        DAY: ["OWASP Top 10"]
    }