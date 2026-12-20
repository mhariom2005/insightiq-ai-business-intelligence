from __future__ import annotations
from dataclasses import dataclass
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

@dataclass
class Chunk:
    text: str
    source: str
    chunk_id: int

class KnowledgeBase:
    """Transparent lexical retrieval baseline. Not represented as embedding-based RAG."""
    def __init__(self):
        self.chunks: list[Chunk] = []
        self.vectorizer = None
        self.matrix = None

    def add_text(self, text: str, source: str, chunk_size: int = 700, overlap: int = 100):
        if chunk_size <= overlap: raise ValueError("chunk_size must be greater than overlap")
        words = text.split()
        start = 0
        while start < len(words):
            part = " ".join(words[start:start + chunk_size])
            if part.strip(): self.chunks.append(Chunk(part, source, len(self.chunks)))
            start += chunk_size - overlap
        self._fit()

    def _fit(self):
        if self.chunks:
            self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            try:
                self.matrix = self.vectorizer.fit_transform([c.text for c in self.chunks])
            except ValueError:
                # All tokens may be filtered (e.g. documents containing only stop words).
                self.vectorizer = None
                self.matrix = None

    def search(self, query: str, k: int = 4) -> list[dict]:
        if not self.chunks or self.vectorizer is None: return []
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix).ravel()
        order = scores.argsort()[::-1][:k]
        return [{"text": self.chunks[i].text, "source": self.chunks[i].source,
                 "chunk_id": self.chunks[i].chunk_id, "score": float(scores[i]),
                 "retrieval_method": "tfidf_lexical_baseline"} for i in order if scores[i] > 0]
