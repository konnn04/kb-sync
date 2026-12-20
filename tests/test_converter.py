from src.converter import build_markdown, html_to_markdown, slug
from tests.conftest import make_article


def test_headings_and_lists():
    md = html_to_markdown("<h2>Title</h2><ul><li>one</li><li>two</li></ul>")
    assert "## Title" in md and "- one" in md and "- two" in md


def test_code_block_is_fenced():
    md = html_to_markdown("<pre><code>x = 1\ny = 2</code></pre>")
    assert "```" in md and "x = 1\ny = 2" in md


def test_relative_link_is_preserved():
    md = html_to_markdown('<a href="/hc/en-us/articles/1-x">other</a>')
    assert "[other](/hc/en-us/articles/1-x)" in md


def test_youtube_iframe_keeps_its_url():
    md = html_to_markdown('<iframe src="https://www.youtube.com/embed/abc"></iframe>')
    assert "https://www.youtube.com/embed/abc" in md


def test_script_and_style_removed():
    md = html_to_markdown("<style>p{}</style><script>alert(1)</script><p>keep</p>")
    assert "keep" in md and "alert" not in md and "p{}" not in md


def test_build_markdown_has_url_line_and_title():
    md = build_markdown(make_article(id=7, title="My title"))
    assert md.startswith("Article URL: https://support.example.com/hc/en-us/articles/7-T\n")
    assert "# My title" in md


def test_conversion_is_deterministic():
    article = make_article(body="<h1>x</h1><p>a&nbsp;b</p>")
    assert build_markdown(article) == build_markdown(article)


def test_slug_comes_from_url():
    assert slug(make_article(id=7)) == "7-T"
