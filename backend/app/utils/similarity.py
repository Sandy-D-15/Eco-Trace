import re
from datetime import datetime, timezone
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def normalize_text(text):
    """
    Normalizes text for NLP comparison:
    - Lowercases
    - Strips leading/trailing whitespace
    - Replaces punctuation with single spaces
    - Collapses multiple whitespace
    """
    if not text:
        return ""
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def calculate_text_similarity(title1, desc1, title2, desc2):
    """
    Calculates TF-IDF cosine similarity between two report text contents.
    Combines normalized title and description with title weighted double.
    Returns float in range [0.0, 1.0].
    """
    doc1 = f"{normalize_text(title1)} {normalize_text(title1)} {normalize_text(desc1)}".strip()
    doc2 = f"{normalize_text(title2)} {normalize_text(title2)} {normalize_text(desc2)}".strip()

    # If both documents are empty
    if not doc1 and not doc2:
        return 0.0
    if not doc1 or not doc2:
        return 0.0

    # If strings are identical after normalization
    if doc1 == doc2:
        return 1.0

    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words='english')
        tfidf_matrix = vectorizer.fit_transform([doc1, doc2])
        sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(float(max(0.0, min(1.0, sim))), 4)
    except ValueError:
        # Fallback to simple token Jaccard similarity if TF-IDF fails (e.g. empty vocab after stop words)
        words1 = set(doc1.split())
        words2 = set(doc2.split())
        if not words1 or not words2:
            return 0.0
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        return round(float(intersection / union) if union > 0 else 0.0, 4)

def calculate_category_similarity(cat1, cat2, related_categories=None):
    """
    Calculates similarity between waste categories.
    Exact match: 1.0
    Related categories (e.g. Mixed Waste): 0.5
    Different categories: 0.0
    """
    if not cat1 or not cat2:
        return 0.0
    c1, c2 = str(cat1).strip().lower(), str(cat2).strip().lower()

    if c1 == c2:
        return 1.0

    related_categories = related_categories or {
        "Mixed Waste": ["Plastic", "Paper", "Organic", "Metal", "Glass", "Other"],
        "Construction Waste": ["Metal", "Other", "Glass"],
        "E-Waste": ["Metal", "Other"],
    }
    for category, related in related_categories.items():
        group = {str(category).strip().lower()}
        group.update(str(item).strip().lower() for item in related)
        if c1 in group and c2 in group:
            return 0.5

    return 0.0

def calculate_time_similarity(dt1, dt2, max_window_days=7):
    """
    Calculates temporal proximity score.
    Closer in time yields a higher score (1.0 for same hour, decaying to 0.0 at max_window_days).
    """
    if not dt1 or not dt2:
        return 0.5

    # Ensure timezone awareness
    if dt1.tzinfo is None:
        dt1 = dt1.replace(tzinfo=timezone.utc)
    if dt2.tzinfo is None:
        dt2 = dt2.replace(tzinfo=timezone.utc)

    diff_seconds = abs((dt1 - dt2).total_seconds())
    diff_days = diff_seconds / 86400.0

    if diff_days > max_window_days:
        return 0.0

    # Linear decay over the window period
    score = 1.0 - (diff_days / max_window_days)
    return round(float(max(0.0, min(1.0, score))), 4)
