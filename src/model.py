# src/model.py
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def rank_resumes(job_description: str, resumes_texts: list, top_k: int = 3):
    """
    job_description: str
    resumes_texts: list of str (same order as filenames passed)
    returns: list of (resume_index, score) sorted desc (top_k)
    """
    # handle empty inputs
    if not job_description or len(resumes_texts) == 0:
        return []

    docs = [job_description] + resumes_texts
    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf_matrix = vectorizer.fit_transform(docs)

    jd_vector = tfidf_matrix[0]
    resume_vectors = tfidf_matrix[1:]
    similarities = cosine_similarity(jd_vector, resume_vectors).flatten()
    ranked_idx = np.argsort(similarities)[::-1][:top_k]
    return [(int(i), float(similarities[i])) for i in ranked_idx]
