from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from scraper import fetch_html, parse_html
from chunker import tokenize_and_chunk
from vector_db import init_pinecone, index_chunks, search_chunks

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_pinecone()


class SearchRequest(BaseModel):
    url: str
    query: str


class IndexRequest(BaseModel):
    url: str


@app.post("/api/search")
async def search(request: SearchRequest):
    try:
        if not request.url or not request.query:
            raise HTTPException(status_code=400, detail="URL and query are required")
        
        results = search_chunks(request.query, url=request.url, top_k=10)
        
        if not results:
            html = fetch_html(request.url)
            text, html_elements = parse_html(html)
            chunks = tokenize_and_chunk(text, html_elements=html_elements)
            
            if not chunks:
                return {"results": [], "message": "No content found on the website"}
            
            index_chunks(chunks, request.url)
            results = search_chunks(request.query, url=request.url, top_k=10)
        
        return {"results": results}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/index")
async def index_website(request: IndexRequest):
    try:
        if not request.url:
            raise HTTPException(status_code=400, detail="URL is required")
        
        html = fetch_html(request.url)
        text, html_elements = parse_html(html)
        chunks = tokenize_and_chunk(text, html_elements=html_elements)
        
        if not chunks:
            return {"message": "No content found to index", "chunks_count": 0}
        
        index_chunks(chunks, request.url)
        
        return {"message": "Website indexed successfully", "chunks_count": len(chunks)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    return {"message": "Website Search API"}

