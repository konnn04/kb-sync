from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    article_id: int
    slug: str
    markdown: str
    hash: str

    @property
    def filename(self) -> str:
        return f"{self.article_id}-{self.hash}.md"


@dataclass(frozen=True)
class RemoteDoc:
    """A document already in the vector store."""
    name: str          # resource name, used for deletion
    display_name: str  # we set this to `<id>-<hash>.md`


@dataclass
class Stats:
    added: int = 0
    updated: int = 0
    skipped: int = 0
    removed: int = 0
    failed: int = 0
    chunks_estimated: int = 0
