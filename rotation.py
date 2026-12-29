from datetime import date

ROTATION_START = date(2026, 12, 28)

ALLOWED_INTERVALS = (0, 30, 60, 120)


def rotation_slot(now, minutes=0):
    if minutes not in ALLOWED_INTERVALS:
        raise ValueError("Invalid rotation interval")

    days = (now.date() - ROTATION_START).days

    if minutes == 0:
        return days

    total_minutes = (
        days * 1440
        + now.hour * 60
        + now.minute
    )

    return total_minutes // minutes


def note_index(now, note_count, minutes=0):
    if note_count <= 0:
        raise ValueError("No study notes available")

    return rotation_slot(now, minutes) % note_count