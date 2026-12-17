import random

from responses import weirdcase


class FixedRng:
    """Stub RNG whose random() always returns the same value."""

    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


ALWAYS = FixedRng(0.0)
NEVER = FixedRng(0.99)


def test_all_flip():
    assert weirdcase("abc def", ALWAYS) == "ABC DEF"


def test_none_flip():
    assert weirdcase("abc def", NEVER) == "abc def"


def test_existing_caps_preserved():
    assert weirdcase("It’s NEVER me", NEVER) == "It’s NEVER me"
    assert weirdcase("It’s NEVER me", ALWAYS) == "IT’S NEVER ME"


def test_non_letters_unchanged():
    assert weirdcase("123 !?… –", ALWAYS) == "123 !?… –"


def test_mentions_preserved():
    assert weirdcase("hi <@!123> and <@&45> in <#67>", ALWAYS) == "HI <@!123> AND <@&45> IN <#67>"


def test_emoji_preserved():
    assert (
        weirdcase("ok <:blob:99> <a:spin:12> :thumbsup:", ALWAYS)
        == "OK <:blob:99> <a:spin:12> :thumbsup:"
    )


def test_url_preserved():
    assert (
        weirdcase("see https://radiospiral.net/x?y=z now", ALWAYS)
        == "SEE https://radiospiral.net/x?y=z NOW"
    )


def test_multichar_upper_left_alone():
    assert weirdcase("straße", ALWAYS) == "STRAßE"


def test_mixes_with_real_rng():
    text = "a" * 200
    result = weirdcase(text, random.Random(1))
    assert result.lower() == text
    assert any(c.isupper() for c in result)
    assert any(c.islower() for c in result)
