import math
import re
from collections import Counter

STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "of", "and", "or", "to", "in",
    "on", "for", "with", "as", "by", "at", "it", "this", "that", "be", "from",
    "what", "which", "how", "why", "when", "do", "does", "can", "its", "than",
}


def tokenize(text):
    words = re.findall(r"\w+", text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 1]


class SimpleRetriever:
    """A small vector store: each chunk becomes a TF-IDF vector, and search uses cosine similarity."""

    def __init__(self, chunks):
        self.chunks = chunks
        self.docs = [Counter(tokenize(c["text"])) for c in chunks]
        n = len(self.docs)
        df = Counter()
        for doc in self.docs:
            df.update(doc.keys())
        self.idf = {w: math.log((n + 1) / (count + 1)) + 1 for w, count in df.items()}
        self.vectors = [self._vectorize(doc) for doc in self.docs]

    def _vectorize(self, counter):
        vec = {w: c * self.idf.get(w, 0) for w, c in counter.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {w: v / norm for w, v in vec.items()}

    def search(self, question, top_k=3):
        q_vec = self._vectorize(Counter(tokenize(question)))
        scored = []
        for i, vec in enumerate(self.vectors):
            score = sum(q_vec[w] * vec.get(w, 0) for w in q_vec)
            scored.append((score, i))
        scored.sort(reverse=True)
        results = []
        for score, i in scored[:top_k]:
            if score > 0:
                results.append({**self.chunks[i], "score": round(score, 3)})
        return results