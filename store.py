# store.py — builds the database. Run once.

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import Chroma

# 1. load the PDF and split it into chunks
docs = PyPDFLoader("constitution.pdf").load()
splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=200)
chunks = splitter.split_documents(docs)

# 2. embed every chunk and save them into the chroma_db folder
embeddings = FastEmbedEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
Chroma.from_documents(chunks, embeddings, persist_directory="chroma_db")

print("built:", len(chunks), "chunks stored in chroma_db")