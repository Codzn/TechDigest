from dataclasses import dataclass

@dataclass
class Article:
    title: str
    url: str
    description: str | None = None
    summary: str | None = None
    category: str | None = None 
    importance: str | None = None 
    score: float | None = None 
    published_at : str | None = None 
    created_at : str | None = None
    embedding : str | None = None


