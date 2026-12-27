
import os
import tempfile

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from auth.router import router as auth_router
from auth.dependencies import get_current_user
from rag.service import ask_question
from rag.ingestion import process_pdf


app = FastAPI(title="DocuMind API")


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://documind-7itj.netlify.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Authentication routes
app.include_router(auth_router)


# Frontend (optional local hosting)
app.mount(
    "/app",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)


# Request model
class ChatRequest(BaseModel):
    question: str


# Health check
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Chat endpoint
@app.post("/chat")
def chat(
    request: ChatRequest,
    current_user=Depends(get_current_user)
):
    answer = ask_question(
        request.question,
        current_user.id
    )

    return {
        "answer": answer
    }


# PDF upload endpoint
@app.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    file_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:

            file_path = temp_file.name

            content = await file.read()
            temp_file.write(content)

        chunks = process_pdf(
            file_path,
            current_user.id
        )

        return {
            "filename": file.filename,
            "chunks": chunks
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )

    finally:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
