from fastapi import FastAPI, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from auth.router import router as auth_router
from rag.service import ask_question
from rag.ingestion import process_pdf
from auth.dependencies import get_current_user



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://documind-7itj.netlify.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)

app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")


class ChatRequest(BaseModel):
    question: str


@app.post("/chat")
def chat(request: ChatRequest,current_user  = Depends(get_current_user)):

    answer = ask_question(request.question, current_user.id)

    return {
        "answer": answer
    }


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...), current_user  = Depends(get_current_user)):

    file_path = f"documents/{file.filename}"

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    chunks = process_pdf(file_path, current_user.id)

    return {
        "filename": file.filename,
        "chunks": chunks
    }