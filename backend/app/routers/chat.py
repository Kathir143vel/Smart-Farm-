"""
RAG Agricultural Chatbot Router
Stack: LangChain + FAISS + sentence-transformers/all-MiniLM-L6-v2 + Groq/Claude LLM
Knowledge base: Agricultural extension PDFs, pesticide manuals, fertilizer guides
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
import httpx, os

router = APIRouter()

SYSTEM_PROMPT = """You are AgriAI, an expert agricultural advisor specializing in Indian farming,
particularly Tamil Nadu crops: paddy, sugarcane, banana, cotton, groundnut, vegetables.
You have expertise in:
- Crop diseases, pests, organic/chemical treatment with Indian brand names
- Soil NPK management and fertilizer scheduling
- NDVI satellite imagery interpretation
- Tamil Nadu climate, monsoon timing, irrigation methods
- Government schemes: PM-KISAN, Soil Health Card, e-NAM
Keep answers practical, specific, and farmer-friendly. Use metric units (kg/ha, ml/L).
Reference ICAR, TNAU (Tamil Nadu Agricultural University) standards when applicable.
When asked about NDVI, pest, or soil readings, give concrete action recommendations."""

class ChatMessage(BaseModel):
    role: str   # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    use_rag: bool = False   # future: toggle FAISS retrieval

class ChatResponse(BaseModel):
    reply: str
    sources: Optional[List[str]] = None

def build_rag_context(query: str) -> str:
    """
    PRODUCTION RAG implementation:
        from langchain_community.vectorstores import FAISS
        from langchain_community.embeddings import HuggingFaceEmbeddings
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        db = FAISS.load_local("faiss_agri_index", embeddings)
        docs = db.similarity_search(query, k=3)
        context = "\n\n".join([d.page_content for d in docs])
        return f"RETRIEVED CONTEXT:\n{context}\n\nUSER QUERY: {query}"

    DEMO: Return empty string (no RAG augmentation).
    """
    return ""

@router.post("/message", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Proxy chat through Claude API (claude-sonnet-4-20250514)."""
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key:
        # Return helpful error if no key configured
        return ChatResponse(reply="⚠ ANTHROPIC_API_KEY not configured on the server. Set it in your environment variables.", sources=None)

    messages = [{"role": m.role, "content": m.content} for m in req.messages]

    # Optionally prepend RAG context to last user message
    if req.use_rag and messages:
        last = messages[-1]
        if last["role"] == "user":
            ctx = build_rag_context(last["content"])
            if ctx:
                messages[-1] = {"role": "user", "content": f"{ctx}\n\n{last['content']}"}

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": api_key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"},
                json={"model": "claude-sonnet-4-20250514", "max_tokens": 1000, "system": SYSTEM_PROMPT, "messages": messages}
            )
        data = resp.json()
        reply = data.get("content", [{}])[0].get("text", "No response")
    except Exception as e:
        reply = f"Error contacting AI service: {str(e)}"

    return ChatResponse(reply=reply, sources=None)
