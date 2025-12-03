import os
import hashlib
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
import time


model = SentenceTransformer('all-MiniLM-L6-v2')
pc: Optional[Pinecone] = None
index_name = "website-chunks"


def init_pinecone():
    global pc
    api_key = os.getenv('PINECONE_API_KEY')
    if not api_key:
        raise ValueError("PINECONE_API_KEY environment variable is not set")
    
    pc = Pinecone(api_key=api_key)
    return pc


def create_index():
    if pc is None:
        init_pinecone()
    
    existing_indexes = [idx.name for idx in pc.list_indexes()]
    
    if index_name not in existing_indexes:
        pc.create_index(
            name=index_name,
            dimension=384,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )
        time.sleep(1)
    
    return pc.Index(index_name)


def index_chunks(chunks: List[Dict], url: str):
    if not chunks:
        return
    
    index = create_index()
    
    url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
    vectors = []
    for i, chunk in enumerate(chunks):
        embedding = model.encode(chunk['text']).tolist()
        vectors.append({
            'id': f"{url_hash}_{i}",
            'values': embedding,
            'metadata': {
                'url': url,
                'text': chunk['text'],
                'token_count': chunk['token_count'],
                'chunk_index': i,
                'html': chunk.get('html', ''),
                'title': chunk.get('title', chunk['text'][:200])
            }
        })
    
    index.upsert(vectors=vectors)


def search_chunks(query: str, url: Optional[str] = None, top_k: int = 10) -> List[Dict]:
    if pc is None:
        init_pinecone()
    
    index = create_index()
    
    query_embedding = model.encode(query).tolist()
    
    filter_dict = {"url": {"$eq": url}} if url else None
    
    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        filter=filter_dict
    )
    
    matches = []
    for match in results.matches:
        matches.append({
            'text': match.metadata['text'],
            'score': match.score,
            'url': match.metadata['url'],
            'token_count': match.metadata.get('token_count', 0),
            'html': match.metadata.get('html', ''),
            'title': match.metadata.get('title', match.metadata['text'][:200])
        })
    
    return matches

