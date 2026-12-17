import pytest
import random

from responses import load_pool, get_random, pick_response


def _write(tmp_path, text, name="pool.txt"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_load_pool_one_per_line(tmp_path):
    assert load_pool(_write(tmp_path, "alpha\nbravo\ncharlie\n")) == ["alpha", "bravo", "charlie"]


def test_load_pool_skips_blanks_and_comments(tmp_path):
    text = "alpha\n\n  # nope\n#also nope\n  bravo  \n"
    assert load_pool(_write(tmp_path, text)) == ["alpha", "bravo"]


def test_load_pool_keeps_colons_quotes_brackets(tmp_path):
    text = '[this braincell intentionally left blank]\nPh\'nglui: "x"\n'
    assert load_pool(_write(tmp_path, text)) == [
        "[this braincell intentionally left blank]",
        'Ph\'nglui: "x"',
    ]


def test_load_pool_utf8(tmp_path):
    text = "They seem to be everywhere…\nDon’t\n"
    assert load_pool(_write(tmp_path, text)) == ["They seem to be everywhere…", "Don’t"]


def test_load_pool_bom_and_crlf(tmp_path):
    p = tmp_path / "bom.txt"
    p.write_bytes(b"\xef\xbb\xbfalpha\r\nbravo\r\n")
    assert load_pool(str(p)) == ["alpha", "bravo"]


def test_load_pool_empty_file(tmp_path):
    assert load_pool(_write(tmp_path, "")) == []


def test_load_pool_only_comments(tmp_path):
    assert load_pool(_write(tmp_path, "# a\n\n# b\n")) == []


def test_load_pool_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_pool("/nonexistent/path.txt")


def test_get_random_returns_item_from_pool():
    pool = ["alpha", "bravo", "charlie"]
    assert get_random(pool) in pool


def test_get_random_empty_pool_returns_none():
    assert get_random([]) is None


def test_pick_response_uses_pool():
    assert pick_response(["abc"], ["xyz"]).lower() == "abc"


def test_pick_response_falls_back():
    assert pick_response([], ["xyz"]).lower() == "xyz"


def test_pick_response_all_empty_returns_none():
    assert pick_response([], []) is None


def test_pick_response_applies_weirdcase():
    result = pick_response(["a" * 50], [], random.Random(3))
    assert result != "a" * 50
    assert result.lower() == "a" * 50
