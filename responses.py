"""Plain-text response pool loader for Igor bot."""

import random
import re
from pathlib import Path

# Discord mentions, custom emoji, :shortcode: emoji and URLs must pass through untouched
_PROTECTED_RE = re.compile(r"<(?:@[!&]?|#)\d+>|<a?:\w+:\d+>|:\w+:|https?://\S+")


def _flip(segment: str, rng) -> str:
    out = []
    for c in segment:
        upper = c.upper()
        if c.islower() and len(upper) == 1 and rng.random() < 0.5:
            out.append(upper)
        else:
            out.append(c)
    return "".join(out)


def weirdcase(text: str, rng: random.Random | None = None) -> str:
    """Randomly uppercase lowercase letters; existing caps and Discord tokens are kept."""
    rng = rng or random
    out = []
    pos = 0
    for m in _PROTECTED_RE.finditer(text):
        out.append(_flip(text[pos:m.start()], rng))
        out.append(m.group())
        pos = m.end()
    out.append(_flip(text[pos:], rng))
    return "".join(out)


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


def pick_response(
    pool: list[str], fallback: list[str], rng: random.Random | None = None
) -> str | None:
    """Pick from pool (or fallback if pool is empty) and weirdcase it. None if both empty."""
    source = pool or fallback
    if not source:
        return None
    return weirdcase((rng or random).choice(source), rng)
