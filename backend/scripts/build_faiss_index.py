"""
Build FAISS vector index from agricultural PDF knowledge base.
Run once: python scripts/build_faiss_index.py

Place your PDFs in backend/knowledge_base/:
  - pesticide_manual.pdf
  - fertilizer_guide.pdf
  - tnau_crop_production.pdf
  - icar_soil_testing.pdf
  - pm_kisan_guide.pdf
"""
import os
from pathlib import Path

def build_index():
    try:
        from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        from langchain_community.embeddings import HuggingFaceEmbeddings
        from langchain_community.vectorstores import FAISS
    except ImportError:
        print("Install: pip install langchain langchain-community faiss-cpu sentence-transformers pypdf")
        return

    kb_dir = Path(__file__).parent.parent / "knowledge_base"
    if not kb_dir.exists() or not list(kb_dir.glob("*.pdf")):
        print(f"No PDFs found in {kb_dir}. Add PDFs and re-run.")
        return

    print("Loading PDFs...")
    loader = DirectoryLoader(str(kb_dir), glob="**/*.pdf", loader_cls=PyPDFLoader)
    docs = loader.load()
    print(f"Loaded {len(docs)} pages from {len(set(d.metadata['source'] for d in docs))} PDFs")

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(docs)
    print(f"Split into {len(chunks)} chunks")

    print("Embedding with all-MiniLM-L6-v2...")
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db = FAISS.from_documents(chunks, embeddings)

    index_path = Path(__file__).parent.parent / "faiss_agri_index"
    db.save_local(str(index_path))
    print(f"✓ FAISS index saved to {index_path}")
    print(f"  {len(chunks)} vectors · {chunks[0].metadata}")

if __name__ == "__main__":
    build_index()
