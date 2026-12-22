import os
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_google_genai import (ChatGoogleGenerativeAI,
                                    GoogleGenerativeAIEmbeddings)

load_dotenv()

PDF_PATH = "sample_data/product_information.pdf"
EMBED_MODEL = "models/gemini-embedding-001"


def read_document(path):
    if str(path).lower().endswith(".txt"):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        reader = PdfReader(path)
        text = "\n".join((p.extract_text() or "") for p in reader.pages)
    if not text.strip():
        raise ValueError("The document has no readable text.")
    return text


def build_store(path):
    text = read_document(path)
    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
    chunks = splitter.split_text(text)
    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBED_MODEL, google_api_key=os.getenv("GEMINI_API_KEY"))
    return Chroma.from_texts(chunks, embeddings)


def answer(store, question):
    docs = store.similarity_search(question, k=4)
    context = "\n\n".join(d.page_content for d in docs)
    prompt = (
        "Answer ONLY from the context below. If the answer is not in the "
        "context, reply exactly: 'This information is not available in the "
        "product document.' Do not guess.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}\nAnswer:")
    llm = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
        google_api_key=os.getenv("GEMINI_API_KEY"), temperature=0)
    content = llm.invoke(prompt).content
    if isinstance(content, list):
        content = "".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content)
    return content.strip()


if __name__ == "__main__":
    store = build_store(PDF_PATH)
    for q in ["What is the warranty period for the Bluetooth Keyboard?",
              "How quickly must delivery damage be reported?",
              "What is the exact battery capacity of the Bluetooth Keyboard?"]:
        print("Q:", q)
        print("A:", answer(store, q), "\n")