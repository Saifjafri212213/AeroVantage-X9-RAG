import os
from pathlib import Path
from hashlib import sha256
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

folder = Path(__file__).parent
load_dotenv(folder / ".env")
pdf = folder / "aerovantage_x9_drone_manual_50p.pdf"


def load_db():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("Set GEMINI_API_KEY in .env first.")

    model = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-2")
    embeddings = GoogleGenerativeAIEmbeddings(model=model, google_api_key=key)
    # Changing the manual or embedding model requires a separate collection.
    name = "x9_" + sha256(pdf.read_bytes() + model.encode()).hexdigest()[:16]
    db = Chroma(collection_name=name, embedding_function=embeddings,
                persist_directory=str(folder / "db"))

    if not db.get(limit=1)["ids"]:
        documents = PyPDFLoader(str(pdf)).load()
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        chunks = splitter.split_documents(documents)
        db.add_documents(chunks)
    return db


if __name__ == "__main__":
    print(len(load_db().get()["ids"]), "chunks stored")
