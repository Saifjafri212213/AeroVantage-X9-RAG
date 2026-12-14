import re
from functools import lru_cache
from offline_ingest import load_db, embed

get_db = lru_cache(maxsize=1)(load_db)


def keywords(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    numbers = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5"}
    ignore = "the can who what where when which does this that from with have will followed aerovantage used indicate".split()
    return {numbers.get(w, w.rstrip("s")) for w in words if (len(w) > 2 or w.isdigit()) and w not in ignore}


def answer(question: str) -> dict:
    """Return an extract from the best matching sentence and its PDF page."""
    missing = {"answer": "[not found]", "sources": []}
    terms = keywords(question)
    if not terms:
        return missing

    db = get_db()
    results = db.query(query_embeddings=embed([question]), n_results=min(8, db.count()))
    best_score = 0
    result = missing
    for chunk, info in zip(results["documents"][0], results["metadatas"][0]):
        for sentence in re.split(r"(?<=[.!?])\s+| - ", chunk):
            if not sentence.endswith((".", "!", "?")):
                continue
            sentence = sentence.lstrip("- ")
            score = len(terms & keywords(sentence)) / len(terms)
            if score >= 0.45 and score > best_score:
                best_score = score
                result = {"answer": sentence, "sources": [info["page"]]}
    return result


if __name__ == "__main__":
    while True:
        question = input("Ask about the X9 (quit to exit): ").strip()
        if question.lower() == "quit":
            break
        print(answer(question))
