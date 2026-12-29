from datetime import datetime, timedelta

import pytest

from rotation import note_index, rotation_slot


START = datetime(2026, 12, 28)


@pytest.mark.parametrize("offset, expected", [
    (0, 0),
    (1, 1),
    (2, 2),
    (3, 3),
    (4, 4),
    (5, 0)
])
def test_daily_rotation(offset, expected):
    day = START + timedelta(days=offset)

    assert note_index(day, 5, 0) == expected


def test_daily_topic_stays_same():
    morning = START + timedelta(hours=8)
    evening = START + timedelta(hours=20)

    assert note_index(morning, 5, 0) == (
        note_index(evening, 5, 0)
    )


@pytest.mark.parametrize("interval", [30, 60, 120])
def test_interval_rotation(interval):
    before = START + timedelta(minutes=interval - 1)
    after = START + timedelta(minutes=interval)

    assert note_index(before, 5, interval) == 0
    assert note_index(after, 5, interval) == 1

    wraparound = START + timedelta(minutes=interval * 5)

    assert note_index(wraparound, 5, interval) == 0


def test_invalid_rotation_interval():
    with pytest.raises(ValueError):
        rotation_slot(START, 15)


def test_empty_study_notes():
    with pytest.raises(ValueError):
        note_index(START, 0)