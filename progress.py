import json
from pathlib import Path


def load_progress(path):
    try:
        data = json.loads(
            Path(path).read_text(encoding="utf-8")
        )

        if isinstance(data, dict):
            return {
                day: [
                    topic for topic in topics
                    if isinstance(topic, str)
                ]
                for day, topics in data.items()
                if isinstance(topics, list)
            }

    except (OSError, ValueError):
        pass

    return {}


def reviewed_topics(progress, day):
    return set(progress.get(day, []))


def mark_reviewed(progress, day, topic):
    updated = dict(progress)

    topics = reviewed_topics(progress, day)
    topics.add(topic)

    updated[day] = sorted(topics)

    return updated


def save_progress(path, progress):
    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary = path.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(progress, indent=2),
        encoding="utf-8"
    )

    temporary.replace(path)