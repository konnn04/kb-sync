import re
from urllib.parse import urlparse

from html_to_markdown import ConversionOptions, convert

_OPTIONS = ConversionOptions(
    heading_style="atx",
    bullets="-",
    code_block_style="backticks",
)


def html_to_markdown(html: str) -> str:
    # html-to-markdown >= 3 returns a result object; the text is in `.content`
    md = convert(html or "", _OPTIONS).content
    md = md.replace("\xa0", " ")
    return re.sub(r"\n{3,}", "\n\n", md).strip()


def build_markdown(article: dict) -> str:
    body = html_to_markdown(article["body"])
    return f"Article URL: {article['html_url']}\n\n# {article['title']}\n\n{body}\n"


def slug(article: dict) -> str:
    # .../articles/58353855836307-How-to-Use-Trash -> 58353855836307-How-to-Use-Trash
    return urlparse(article["html_url"]).path.rsplit("/", 1)[-1]
