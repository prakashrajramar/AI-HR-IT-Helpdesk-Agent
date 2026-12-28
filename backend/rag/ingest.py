import re
import json
import math
from pathlib import Path
from collections import Counter

import numpy as np
import faiss


BASE_DIR = Path(__file__).resolve().parents[1]

DOCUMENTS_DIR = BASE_DIR / "documents"
VECTOR_DIR = BASE_DIR / "vectorstore"

VECTOR_DIR.mkdir(exist_ok=True)


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def load_documents():
    chunks = []

    for file in sorted(DOCUMENTS_DIR.glob("*.txt")):

        text = file.read_text(encoding="utf-8")

        sections = re.split(
            r"(?=Section \d+:)",
            text
        )

        for section in sections:

            section = section.strip()

            if section.startswith("Section"):

                chunks.append({
                    "source": file.name,
                    "section": section.splitlines()[0],
                    "content": section
                })

    return chunks


def build_index():

    chunks = load_documents()

    if not chunks:
        raise ValueError("No policy sections found.")

    documents = [
        tokenize(chunk["content"])
        for chunk in chunks
    ]

    vocabulary = sorted({
        word
        for document in documents
        for word in document
    })

    word_index = {
        word: i
        for i, word in enumerate(vocabulary)
    }

    total_docs = len(documents)

    idf = {}

    for word in vocabulary:

        frequency = sum(
            word in document
            for document in documents
        )

        idf[word] = math.log(
            (1 + total_docs) / (1 + frequency)
        ) + 1

    vectors = np.zeros(
        (total_docs, len(vocabulary)),
        dtype="float32"
    )

    for i, document in enumerate(documents):

        counts = Counter(document)

        for word, count in counts.items():

            tf = count / len(document)

            vectors[i, word_index[word]] = (
                tf * idf[word]
            )

    faiss.normalize_L2(vectors)

    index = faiss.IndexFlatIP(len(vocabulary))

    index.add(vectors)

    faiss.write_index(
        index,
        str(VECTOR_DIR / "policy.index")
    )

    metadata = {
        "chunks": chunks,
        "vocabulary": vocabulary,
        "idf": idf
    }

    with open(
        VECTOR_DIR / "metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(metadata, file, indent=4)

    print("Vector database created successfully!")
    print("Total policy sections:", len(chunks))
    print("Vocabulary size:", len(vocabulary))
    print("Total vectors:", index.ntotal)


if __name__ == "__main__":
    build_index()