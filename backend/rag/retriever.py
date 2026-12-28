import json
import re
from pathlib import Path
from collections import Counter

import numpy as np
import faiss


BASE_DIR = Path(__file__).resolve().parents[1]

VECTOR_DIR = BASE_DIR / "vectorstore"


# Load FAISS index
index = faiss.read_index(
    str(VECTOR_DIR / "policy.index")
)


# Load metadata
with open(
    VECTOR_DIR / "metadata.json",
    "r",
    encoding="utf-8"
) as file:

    metadata = json.load(file)


chunks = metadata["chunks"]
vocabulary = metadata["vocabulary"]
idf = metadata["idf"]


word_index = {
    word: i
    for i, word in enumerate(vocabulary)
}


def tokenize(text):

    return re.findall(
        r"[a-z0-9]+",
        text.lower()
    )


def retrieve_documents(query, top_k=3):

    tokens = tokenize(query)

    if not tokens:
        return []

    counts = Counter(tokens)

    vector = np.zeros(
        (1, len(vocabulary)),
        dtype="float32"
    )

    for word, count in counts.items():

        if word in word_index:

            tf = count / len(tokens)

            vector[0, word_index[word]] = (
                tf * idf[word]
            )

    if not np.any(vector):
        return []

    faiss.normalize_L2(vector)

    scores, indices = index.search(
        vector,
        top_k
    )

    results = []

    for score, idx in zip(
        scores[0],
        indices[0]
    ):

        if idx == -1 or score < 0.30:
            continue

        chunk = chunks[idx]

        results.append({
            "source": chunk["source"],
            "section": chunk["section"],
            "content": chunk["content"],
            "score": round(float(score), 4)
        })

    return results