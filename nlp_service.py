"""
NLP Analysis Service
Uses spaCy for:
  - Keyword extraction (noun chunks + named entities)
  - Intent/topic detection (rule-based + frequency analysis)
  - Summary generation (extractive, top sentences)
  - TF-IDF-style similarity scoring with NumPy
"""
import re
import numpy as np
from collections import Counter
from typing import List, Tuple, Dict

# ── spaCy setup ──────────────────────────────────────────────────────────────
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except (ImportError, OSError):
    nlp = None
    SPACY_AVAILABLE = False
    print("[NLP] spaCy model not found – falling back to regex NLP")

# ── Intent taxonomy ───────────────────────────────────────────────────────────
INTENT_TAXONOMY: Dict[str, List[str]] = {
    "Finance & Business":   ["revenue", "profit", "budget", "investment", "financial", "market", "sales", "cost", "expense"],
    "Healthcare & Medicine":["health", "medical", "patient", "treatment", "disease", "clinical", "hospital", "diagnosis"],
    "Technology & AI":      ["algorithm", "machine learning", "neural", "software", "data", "model", "ai", "artificial", "deep learning", "api"],
    "Legal & Compliance":   ["contract", "law", "regulation", "compliance", "agreement", "legal", "policy", "rights"],
    "Research & Science":   ["research", "study", "analysis", "experiment", "hypothesis", "findings", "methodology"],
    "Education":            ["student", "learning", "course", "curriculum", "academic", "university", "training"],
    "Marketing & Sales":    ["campaign", "brand", "audience", "conversion", "lead", "product", "strategy", "advertising"],
    "Operations & Logistics":["supply chain", "logistics", "operations", "inventory", "process", "workflow", "delivery"],
}

STOPWORDS = {
    "the","a","an","is","it","in","on","at","to","of","and","or","but","for",
    "with","this","that","are","was","were","be","been","have","has","had",
    "will","would","could","should","may","might","do","does","did","not",
    "from","by","as","if","so","we","you","he","she","they","their","our",
    "its","also","which","who","what","when","how","all","more","into","can"
}


def _clean(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    return text.strip()


def _tokenize(text: str) -> List[str]:
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    return [w for w in words if w not in STOPWORDS]


def extract_keywords_spacy(text: str, top_n: int = 12) -> List[str]:
    doc = nlp(text)
    candidates = []
    # Named entities
    candidates += [ent.text.lower() for ent in doc.ents if len(ent.text) > 2]
    # Noun chunks
    candidates += [chunk.root.lemma_.lower() for chunk in doc.noun_chunks if len(chunk.text) > 2]
    freq = Counter(candidates)
    return [kw for kw, _ in freq.most_common(top_n) if kw not in STOPWORDS]


def extract_keywords_fallback(text: str, top_n: int = 12) -> List[str]:
    tokens = _tokenize(text)
    freq = Counter(tokens)
    return [w for w, _ in freq.most_common(top_n * 2) if len(w) > 3][:top_n]


def extract_keywords(text: str, top_n: int = 12) -> List[str]:
    if SPACY_AVAILABLE:
        return extract_keywords_spacy(text, top_n)
    return extract_keywords_fallback(text, top_n)


def detect_intent(text: str, keywords: List[str]) -> Tuple[str, float]:
    text_lower = text.lower()
    scores: Dict[str, float] = {}
    for category, terms in INTENT_TAXONOMY.items():
        hits = sum(1 for t in terms if t in text_lower)
        kw_hits = sum(1 for kw in keywords for t in terms if t in kw)
        scores[category] = hits + kw_hits * 1.5
    best = max(scores, key=scores.get)
    total = sum(scores.values()) or 1
    confidence = round(min(scores[best] / total * 3, 1.0), 2)
    if scores[best] == 0:
        return "General Content", 0.40
    return best, confidence


def generate_summary(text: str, max_sentences: int = 3) -> str:
    """Extractive summary: score sentences by keyword density."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    sentences = [s.strip() for s in sentences if len(s.split()) > 5]
    if not sentences:
        return text[:300] + "..."

    keywords = set(extract_keywords(text, top_n=15))
    scored = []
    for s in sentences:
        words = set(_tokenize(s))
        score = len(words & keywords) / (len(words) + 1)
        scored.append((score, s))

    scored.sort(key=lambda x: -x[0])
    top = [s for _, s in scored[:max_sentences]]
    # Restore original order
    ordered = [s for s in sentences if s in top]
    return " ".join(ordered[:max_sentences])


def compute_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """Cosine similarity between two vectors."""
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(vec_a, vec_b) / (norm_a * norm_b))


def build_tfidf_vector(text: str, vocabulary: List[str]) -> np.ndarray:
    """Simple TF vector over a shared vocabulary."""
    tokens = _tokenize(text)
    freq = Counter(tokens)
    total = len(tokens) or 1
    return np.array([freq.get(w, 0) / total for w in vocabulary], dtype=np.float32)


def analyze_text(text: str) -> dict:
    """Full NLP pipeline → returns structured analysis."""
    cleaned = _clean(text)
    keywords = extract_keywords(cleaned)
    intent, confidence = detect_intent(cleaned, keywords)
    summary = generate_summary(cleaned)
    word_count = len(cleaned.split())
    return {
        "keywords": keywords,
        "intent": intent,
        "confidence": confidence,
        "summary": summary,
        "word_count": word_count,
        "spacy_used": SPACY_AVAILABLE,
    }
