from pathlib import Path
import re
from collections import Counter
import math

class LocalRetriever:
    """Small dependency-light TF-IDF-like retriever over Markdown maintenance documents."""
    def __init__(self, knowledge_dir: str = "knowledge_base"):
        self.knowledge_dir = Path(knowledge_dir)
        self.documents: list[dict] = []
        self._load()

    @staticmethod
    def _tokens(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def _load(self) -> None:
        self.documents.clear()
        if not self.knowledge_dir.exists():
            return
        for path in sorted(self.knowledge_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            self.documents.append({"id": path.stem, "title": text.splitlines()[0].lstrip("# "),
                                   "content": text, "tokens": self._tokens(text)})

    def search(self, query: str, limit: int = 4) -> list[dict]:
        q = set(self._tokens(query))
        scored = []
        for doc in self.documents:
            words = doc["tokens"]
            counts = Counter(words)
            score = sum((1 + math.log(counts[t])) for t in q if counts[t]) / max(1, len(q))
            if score:
                scored.append((score, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"id": d["id"], "title": d["title"], "snippet": d["content"][:500],
                 "score": round(s, 4)} for s, d in scored[:limit]]

    def all_documents(self) -> list[dict]:
        return [{"id": d["id"], "title": d["title"], "content": d["content"]} for d in self.documents]
