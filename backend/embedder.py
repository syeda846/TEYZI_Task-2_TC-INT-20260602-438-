# backend/embedder.py
# Lazy loading — model sirf tab load hoga jab pehli baar use ho
# Yeh Render free tier ke liye RAM crash fix karta hai

from sentence_transformers import SentenceTransformer
import numpy as np

# Global variable — startup pe None rahega
_model = None


def get_model():
    """
    Model ko lazily load karta hai.
    Pehli baar call hone pe download/load hoga,
    baad mein cached rahega.
    """
    global _model
    if _model is None:
        print("Loading embedding model...")
        _model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Model loaded successfully!")
    return _model


def embed_text(text: str) -> np.ndarray:
    """
    Single text ko vector mein convert karta hai.
    Returns: numpy array of shape (384,)
    """
    model = get_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding


def embed_multiple(texts: list) -> np.ndarray:
    """
    Multiple texts ko ek saath embed karta hai.
    Batch processing — zyada fast hai.
    Returns: numpy array of shape (n_texts, 384)
    """
    model = get_model()
    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=False
    )
    return embeddings


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    Do vectors ke beech similarity calculate karta hai.
    Returns: float between 0.0 and 1.0
    1.0 = identical, 0.0 = completely different
    """
    dot_product = np.dot(vec1, vec2)
    magnitude = np.linalg.norm(vec1) * np.linalg.norm(vec2)

    if magnitude == 0:
        return 0.0

    similarity = float(np.clip(dot_product / magnitude, -1.0, 1.0))
    return similarity


def prepare_resume_text(candidate: dict) -> str:
    """
    Candidate dictionary ko embedding ke liye
    clean text mein convert karta hai.
    Skills ko double weight deta hai for better matching.
    """
    parts = []

    if candidate.get("skills"):
        skills_text = " ".join(candidate["skills"])
        parts.append(f"Skills: {skills_text}")
        parts.append(f"Technical expertise: {skills_text}")  # double weight

    if candidate.get("experience"):
        experience_text = " ".join(candidate["experience"])
        parts.append(f"Experience: {experience_text}")

    if candidate.get("education"):
        education_text = " ".join(candidate["education"])
        parts.append(f"Education: {education_text}")

    return "\n".join(parts)


def prepare_jd_text(job_description: str) -> str:
    """
    Job description text ko clean karta hai embedding ke liye.
    """
    cleaned = " ".join(job_description.strip().split())
    return cleaned


def score_candidate(candidate: dict, job_description: str) -> float:
    """
    Ek candidate ko job description ke against score karta hai.
    Returns: float 0.0 to 1.0 (similarity score)
    """
    resume_text = prepare_resume_text(candidate)
    jd_text = prepare_jd_text(job_description)

    resume_vector = embed_text(resume_text)
    jd_vector = embed_text(jd_text)

    score = cosine_similarity(resume_vector, jd_vector)
    return score


# ── TEST BLOCK ────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    sys.path.append(".")
    from backend.parser import extract_text_from_pdf
    from backend.extractor import extract_all

    print("\n" + "="*50)
    print("  EMBEDDER TEST")
    print("="*50)

    print("\n1. Loading resume...")
    raw_text = extract_text_from_pdf(
        "data/sample_resumes/Syeda_Zahra_Saeed_Resume.pdf"
    )
    candidate = extract_all(raw_text)
    print(f"   Candidate: {candidate['name']}")

    job_description = """
    We are looking for a Junior AI Engineer with experience in Python,
    machine learning, and NLP. The candidate should have hands-on
    experience building ML pipelines, REST APIs, and deploying models.
    Knowledge of FastAPI, Scikit-learn, and Git is required.
    """

    print("\n2. Scoring candidate...")
    score = score_candidate(candidate, job_description)

    print(f"\n{'='*50}")
    print(f"  MATCH SCORE: {score:.2%}")
    print(f"{'='*50}")

    print("\n3. Quick similarity tests:")
    tests = [
        ("Python ML engineer", "Python machine learning developer"),
        ("Python ML engineer", "Java backend developer"),
        ("NLP transformer models", "natural language processing BERT"),
        ("cooking recipes", "machine learning engineer"),
    ]
    for t1, t2 in tests:
        v1 = embed_text(t1)
        v2 = embed_text(t2)
        sim = cosine_similarity(v1, v2)
        print(f"  '{t1}' vs '{t2}'")
        print(f"  → Similarity: {sim:.2%}\n")