# ?? AgriAI — Precision Farm Intelligence Platform

Full-stack AI-powered agriculture platform for Indian farmers.

## Stack
| Layer | Technology |
|---|---|
| Frontend | Next.js 14 (App Router) + TypeScript + Tailwind |
| Backend | FastAPI (Python 3.11) |
| NDVI Model | EfficientNet-B0 (google/efficientnet-b0) |
| Soil Model | XGBoost / scikit-learn |
| Pest Model | MobileNet-V2 (PlantVillage, 38 classes) |
| RAG | LangChain + FAISS + sentence-transformers/all-MiniLM-L6-v2 |
| LLM | Claude (claude-sonnet-4-20250514) |
| Auth | Clerk |
| Deploy | Vercel (frontend) + Railway/Render (backend) |
| Monitoring | Sentry |
| Email | Resend |
| Analytics | PostHog |

## Modules
1. **Farm Map** — Grid overlay with NDVI heatmap per cell
2. **NDVI Risk** — Upload satellite image ? EfficientNet risk per cell
3. **Soil Analysis** — NPK/pH ? deficiency + fertilizer recommendation
4. **Pest Detector** — Leaf image ? MobileNet disease ID + pesticide
5. **AI Advisor** — Claude RAG chatbot with agri knowledge base
6. **Alerts** — Auto-triggered on threshold breach

## Deploy Frontend to Vercel

`ash
cd frontend
npm install
vercel --prod
`

Set env vars in Vercel dashboard:
- BACKEND_URL = your FastAPI backend URL (Railway/Render)

## Deploy Backend to Railway

`ash
# In Railway dashboard:
# 1. New Project ? Deploy from GitHub ? select /backend folder
# 2. Add env var: ANTHROPIC_API_KEY=sk-ant-...
# 3. Railway auto-detects Dockerfile
`

Or deploy to Render:
`ash
# render.yaml included — connect GitHub repo ? auto deploy
`

## Local Development

`ash
# Frontend
cd frontend && npm install && npm run dev   # http://localhost:3000

# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload             # http://localhost:8000
`

## Swap Demo ? Production Models

Each router has a clearly marked PRODUCTION replacement code block:

- ackend/app/routers/ndvi.py ? Replace infer_ndvi_from_patch() with EfficientNet-B0
- ackend/app/routers/pest.py ? Replace un_mobilenet_inference() with MobileNet-V2 from HuggingFace
- ackend/app/routers/soil.py ? Replace rule-based logic with trained XGBoost model
- ackend/app/routers/chat.py ? Build FAISS index from PDFs, enable use_rag=True

## NDVI Model (HuggingFace)
`python
from transformers import AutoImageProcessor, EfficientNetForImageClassification
processor = AutoImageProcessor.from_pretrained( google/efficientnet-b0)
model = EfficientNetForImageClassification.from_pretrained(your-finetuned-ndvi-checkpoint)
`

## Pest Model (HuggingFace)
`python
from transformers import AutoImageProcessor, AutoModelForImageClassification
processor = AutoImageProcessor.from_pretrained(linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification)
model = AutoModelForImageClassification.from_pretrained(linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification)
`

## RAG Build Script
`ash
cd backend
python scripts/build_faiss_index.py  # chunks PDFs ? FAISS index
`
