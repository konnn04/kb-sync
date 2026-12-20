from src.hashing import content_hash, normalize


def test_hash_is_stable_and_12_chars():
    assert content_hash("abc\n") == content_hash("abc\n")
    assert len(content_hash("abc\n")) == 12


def test_one_character_change_changes_hash():
    assert content_hash("abc\n") != content_hash("abd\n")


def test_normalize_ignores_line_endings_and_trailing_spaces():
    assert normalize("a  \r\nb\r\n") == normalize("a\nb")
    assert content_hash(normalize("a  \r\nb")) == content_hash(normalize("a\nb\n"))
