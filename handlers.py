"""Message matchers for Igor bot. Each function takes message text, returns bool."""

import random
import re
from enum import Enum, auto

_GREETING_RE = re.compile(
    r"\b(?:hi|hey|hoi|yo|hai|hello|howdy|greetings|sup"
    r"|good\s+(?:morning|day|afternoon|evening))\b",
    re.IGNORECASE,
)
_GOODNIGHT_RE = re.compile(
    r"\b(?:bye|nite|night|later|vista|goodbye|dreams"
    r"|see\s+you|bai|good\s*night|ttfn|syl|nini)\b",
    re.IGNORECASE,
)
_THANKS_RE = re.compile(
    r"\bthanks?\b|\bthanky?\b|\bthankies\b|\bcheers\b|\bty\b",
    re.IGNORECASE,
)


def matches_greeting(text: str) -> bool:
    return bool(_GREETING_RE.search(text))


def matches_goodnight(text: str) -> bool:
    return bool(_GOODNIGHT_RE.search(text))


def matches_thanks(text: str) -> bool:
    return bool(_THANKS_RE.search(text))


# Probability constants — tune these to adjust Igor's chattiness
GREETING_PROBABILITY = 1.0
GOODNIGHT_PROBABILITY = 1.0
THANKS_PROBABILITY = 0.98
SNARK_PROBABILITY = 0.90


class MatchResult(Enum):
    GREETING = auto()
    GOODNIGHT = auto()
    THANKS = auto()
    SNARK = auto()


def dispatch(text: str, is_mentioned: bool) -> MatchResult | None:
    """Run text through matcher chain in priority order. Returns match type or None."""
    # Igor only responds when mentioned or DMed
    if not is_mentioned:
        return None

    # 1. Greeting
    if matches_greeting(text) and random.random() < GREETING_PROBABILITY:
        return MatchResult.GREETING

    # 2. Goodnight
    if matches_goodnight(text) and random.random() < GOODNIGHT_PROBABILITY:
        return MatchResult.GOODNIGHT

    # 3. Thanks
    if matches_thanks(text) and random.random() < THANKS_PROBABILITY:
        return MatchResult.THANKS

    # 4. Catch-all snark
    if random.random() < SNARK_PROBABILITY:
        return MatchResult.SNARK

    return None


DEFAULT_BOT_NAME = "igor"


def resolve_bot_name(raw: str | None) -> str:
    """Normalize BOT_NAME from the environment; blank or missing means the default."""
    name = (raw or "").strip().lower()
    return name or DEFAULT_BOT_NAME


def mentions_name(text: str, name: str) -> bool:
    """True if name appears as a whole word ('igor', "Igor's"), not inside 'vigorous'."""
    return bool(re.search(rf"\b{re.escape(name)}\b", text, re.IGNORECASE))
