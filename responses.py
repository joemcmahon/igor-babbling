"""Plain-text response pool loader for Igor bot."""

import random
from pathlib import Path


def load_pool(filepath: str | Path) -> list[str]:
    """Load one response per line. Blank lines and lines starting with '#' are skipped."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Response pool not found: {filepath}")
    text = path.read_text(encoding="utf-8-sig")
    lines = (line.strip() for line in text.splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def get_random(pool: list[str]) -> str | None:
    """Return a random item from a pool, or None if empty."""
    if not pool:
        return None
    return random.choice(pool)
