"""Shared helpers for authoring exercise packs.

Each exercise is a plain dict so packs stay readable and diff-friendly.
The generator validates the important invariants before writing any files.
"""

REQUIRED = [
    "id", "slug", "title", "difficulty", "kind", "time_minutes",
    "objective", "theory", "apis", "requirements", "constraints",
    "tests", "stub", "solution", "wrong", "test",
    "hints", "learned", "why", "compiler", "runtime", "mistakes",
    "real_world",
]


def ex(**kw):
    missing = [k for k in REQUIRED if k not in kw]
    if missing:
        raise ValueError(f"exercise {kw.get('id', '?')} missing fields: {missing}")
    kw.setdefault("manual_review", [])
    kw.setdefault("docs", None)
    # Extra workspace dependencies this exercise's crate needs (e.g. ["tokio-tungstenite"]).
    kw.setdefault("deps", [])
    if len(kw["hints"]) < 3:
        raise ValueError(f"exercise {kw['id']} needs at least 3 hints")
    if len(kw["hints"]) != 3:
        raise ValueError(f"exercise {kw['id']} should use exactly 3 hint levels")
    return kw
