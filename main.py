# main.py — South African Constitution RAG API
# Hybrid retrieval (vector + keyword) -> rerank -> grounded, cited answer.

from dotenv import load_dotenv
from anthropic import Anthropic
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.retrievers import BM25Retriever
from langchain_community.document_compressors import FlashrankRerank
from py_rust_stemmers import SnowballStemmer

app = FastAPI()
load_dotenv()
client = Anthropic()

# ---------- startup: load everything once ----------

# 1. vector search over the store store.py built
embeddings = FastEmbedEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
db = Chroma(persist_directory="chroma_db", embedding_function=embeddings)

# 2. keyword (BM25) search over the same chunks, with stemming
_stemmer = SnowballStemmer("english")
def _preprocess(text):
    return [_stemmer.stem_word(t) for t in text.lower().split()]

docs = PyPDFLoader("constitution.pdf").load()
splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=200)
chunks = splitter.split_documents(docs)
bm25 = BM25Retriever.from_documents(chunks, preprocess_func=_preprocess)
bm25.k = 15

# 3. reranker: scores each candidate chunk against the question directly
reranker = FlashrankRerank(top_n=5)


class AskQuestion(BaseModel):
    question: str


def answer(question):
    # gather candidates from BOTH searches
    vector_hits = db.similarity_search(question, k=15)
    keyword_hits = bm25.invoke(question)[:15]

    # merge into one pool, drop duplicates
    seen, results = set(), []
    for v, k in zip(vector_hits, keyword_hits):
        for chunk in (v, k):
            if chunk.page_content not in seen:
                seen.add(chunk.page_content)
                results.append(chunk)
    results = results[:6]


    # ground the model on only those chunks
    context = "\n\n".join(chunk.page_content for chunk in results)
    prompt = f"""Answer the question using ONLY the context below.
If the answer isn't in the context, say you don't know.
Write in plain sentences. Do not use markdown, bold, or asterisks.

Context:
{context}

Question: {question}"""

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}],
    )

    pages = sorted(set(chunk.metadata["page"] for chunk in results))
    return {"answer": response.content[0].text, "sources": pages}


@app.get("/", response_class=HTMLResponse)
def home():
    with open("index.html", encoding="utf-8") as f:
        return f.read()


@app.post("/ask")
def post_question(askq: AskQuestion):
    return answer(askq.question)