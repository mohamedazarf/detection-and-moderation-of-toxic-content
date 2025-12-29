from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from extract_logic import extract_articles

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # à sécuriser si besoin
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExtractRequest(BaseModel):
    keywords: list[str]

@app.post("/extract")
def extract(request: ExtractRequest):
    result = extract_articles(request.keywords)
    return result
