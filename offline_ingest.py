from pathlib import Path
from hashlib import sha256
import chromadb
import pymupdf
from sklearn.feature_extraction.text import HashingVectorizer

folder = Path(__file__).parent
pdf = folder / "aerovantage_x9_drone_manual_50p.pdf"
vectorizer = HashingVectorizer(n_features=2048, stop_words="english", ngram_range=(1, 2))


def embed(texts):
    return vectorizer.transform(texts).toarray().tolist()


def load_db():
    client = chromadb.PersistentClient(path=str(folder / "chroma_db"))
    name = "manual_v2_" + sha256(pdf.read_bytes()).hexdigest()[:16]
    db = client.get_or_create_collection(name, embedding_function=None)
    if db.count():
        return db

    chunks, pages = [], []
    with pymupdf.open(pdf) as manual:
        for page in manual:
            text = page.get_text().split("Operational Compliance Note")[0]
            lines = text.splitlines()
            for i, line in enumerate(lines):
                if line.startswith("SECTION "):
                    lines = lines[i + 1:]
                    break
            words = " ".join(lines).split()
            # Keep 20 words from the previous chunk and stay on the same page.
            for start in range(0, len(words), 100):
                chunks.append(" ".join(words[start:start + 120]))
                pages.append({"page": page.number + 1})
                if start + 120 >= len(words):
                    break

    db.add(ids=[str(i) for i in range(len(chunks))], documents=chunks,
           embeddings=embed(chunks), metadatas=pages)
    return db


if __name__ == "__main__":
    print(load_db().count(), "chunks stored")
