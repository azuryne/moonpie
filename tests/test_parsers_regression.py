"""
Regression tests for the PDF parser. 

"""

from ingest.parsers import _clean_text


def test_null_bytes_are_stripped():
    """
    REGREESSION: PDF text with null bytes crashed Postgres on insert

    Bug: pypdf sometimes extracts \\x00 (null bytes) that Postgres rejects
    with 'invalid byte sequence for encoding UTF8: 0x00'. _clean_text must
    remove them so the text is safe to store.
    """

    dirty_extract = "String theory\x00 is about \x00 vibrating strings"
    cleaned = _clean_text(dirty_extract)

    assert "\x100" not in cleaned, "null bytes must be stripped"
    assert "String theory" in cleaned
    assert "vibrating strings" in cleaned

def test_control_chars_are_stripped():
    """REGRESSION: stray control characters also caused DB issues.

    C0 control chars (except tab/newline/carriage return) should be removed
    while normal text and useful whitespace are preserved.
    """
    dirty = "Hello\x07world\x0c!"   # \x07 = bell, \x0c = form feed
    cleaned = _clean_text(dirty)

    assert "\x07" not in cleaned
    assert "\x0c" not in cleaned
    assert "Hello" in cleaned
    assert "world" in cleaned


def test_normal_whitespace_is_preserved():
    """Tabs, newlines, and spaces must survive cleaning — they're meaningful."""
    text = "Line one\nLine two\tindented"
    cleaned = _clean_text(text)

    assert "\n" in cleaned, "newlines should be kept"
    assert "\t" in cleaned, "tabs should be kept"
    assert "Line one" in cleaned