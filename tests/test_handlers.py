import pytest
from unittest.mock import patch
from handlers import (
    matches_greeting,
    matches_goodnight,
    matches_thanks,
    dispatch,
    mentions_name,
    resolve_bot_name,
    MatchResult,
)


class TestMatchesGreeting:
    def test_matches_hi(self):
        assert matches_greeting("hi igor")

    def test_matches_hello(self):
        assert matches_greeting("hello there")

    def test_matches_good_morning(self):
        assert matches_greeting("good morning everyone")

    def test_matches_sup(self):
        assert matches_greeting("sup")

    def test_matches_howdy(self):
        assert matches_greeting("howdy partner")

    def test_rejects_unrelated(self):
        assert not matches_greeting("what is the track?")

    def test_rejects_highway(self):
        assert not matches_greeting("take the highway")


class TestMatchesGoodnight:
    def test_matches_goodnight(self):
        assert matches_goodnight("good night everyone")

    def test_matches_bye(self):
        assert matches_goodnight("bye igor")

    def test_matches_nini(self):
        assert matches_goodnight("nini")

    def test_matches_ttfn(self):
        assert matches_goodnight("ttfn!")

    def test_matches_see_you(self):
        assert matches_goodnight("see you later")

    def test_rejects_unrelated(self):
        assert not matches_goodnight("what time is it?")


class TestMatchesThanks:
    def test_matches_thanks(self):
        assert matches_thanks("thanks igor")

    def test_matches_thank(self):
        assert matches_thanks("thank you")

    def test_matches_cheers(self):
        assert matches_thanks("cheers mate")

    def test_matches_ty(self):
        assert matches_thanks("ty!")

    def test_rejects_unrelated(self):
        assert not matches_thanks("play something good")


class TestDispatch:
    def test_greeting_requires_mention(self):
        result = dispatch("hello everyone", is_mentioned=False)
        assert result is None

    def test_greeting_with_mention(self):
        result = dispatch("hello igor", is_mentioned=True)
        assert result == MatchResult.GREETING

    def test_goodnight_with_mention(self):
        result = dispatch("goodnight igor", is_mentioned=True)
        assert result == MatchResult.GOODNIGHT

    @patch("handlers.random.random", return_value=0.50)
    def test_thanks_with_mention(self, mock_rand):
        result = dispatch("thanks igor", is_mentioned=True)
        assert result == MatchResult.THANKS

    @patch("handlers.random.random", return_value=0.50)
    def test_catchall_with_mention_no_match(self, mock_rand):
        result = dispatch("you're weird igor", is_mentioned=True)
        assert result == MatchResult.SNARK

    def test_no_mention_returns_none(self):
        result = dispatch("just chatting about stuff", is_mentioned=False)
        assert result is None

    @patch("handlers.random.random", return_value=0.95)
    def test_thanks_still_fires_under_threshold(self, mock_rand):
        result = dispatch("thanks igor", is_mentioned=True)
        assert result == MatchResult.THANKS

    @patch("handlers.random.random", side_effect=[0.99, 0.50])
    def test_thanks_blocked_by_probability(self, mock_rand):
        result = dispatch("thanks igor", is_mentioned=True)
        # 0.99 > 0.98, thanks blocked, falls through to snark (0.50 < 0.90)
        assert result == MatchResult.SNARK

    @patch("handlers.random.random", return_value=0.95)
    def test_snark_blocked_by_probability(self, mock_rand):
        result = dispatch("you're weird igor", is_mentioned=True)
        # 0.95 > 0.90, snark blocked
        assert result is None

    @patch("handlers.random.random", return_value=0.50)
    def test_strategy_request_gets_snark(self, mock_rand):
        result = dispatch("igor, give me a strategy", is_mentioned=True)
        assert result == MatchResult.SNARK

    def test_no_oblique_member(self):
        assert not hasattr(MatchResult, "OBLIQUE")


class TestNameMatching:
    def test_matches_bare_name(self):
        assert mentions_name("hey igor, you there?", "igor")

    def test_matches_case_insensitive(self):
        assert mentions_name("IGOR!", "igor")

    def test_matches_possessive(self):
        assert mentions_name("is that Igor's lab?", "igor")

    def test_rejects_name_inside_words(self):
        assert not mentions_name("a vigorous, rigorous debate", "igor")

    def test_blank_bot_name_defaults_to_igor(self):
        assert resolve_bot_name("") == "igor"
        assert resolve_bot_name("   ") == "igor"
        assert resolve_bot_name(None) == "igor"

    def test_bot_name_normalized(self):
        assert resolve_bot_name(" Fritz ") == "fritz"
