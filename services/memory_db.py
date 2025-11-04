# app/services/memory_db.py
import os
import requests
import json
import chromadb  # or your chosen vector store

FIREWORKS_API_KEY = os.getenv("FIREWORKS_API_KEY", "")
EMBEDDING_URL = "https://api.fireworks.ai/inference/v1/embeddings"

# initialize vector store
chroma_client = chromadb.Client()
collection = chroma_client.get_or_create_collection("memory_entries")

def get_fireworks_embedding(text: str):
    headers = {
        "Authorization": f"Bearer {FIREWORKS_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "accounts/fireworks/models/qwen3-embedding-8b",
        "input": text
    }
    response = requests.post(EMBEDDING_URL, headers=headers, json=payload)
    if response.status_code != 200:
        print(f"[Fireworks Embedding Error] {response.status_code} {response.text}")
        return None
    data = response.json()
    embedding = data["data"][0]["embedding"]
    return embedding

def store_memory_entry(query: str, response: str):
    embedding = get_fireworks_embedding(query)
    if embedding is None:
        return {"status": "error", "message": "Failed to fetch embedding"}

    doc_id = f"mem_{len(collection.get()['ids']) + 1}"
    collection.add(
        ids=[doc_id],
        embeddings=[embedding],
        metadatas=[{"query": query, "response": response}],
        documents=[query]
    )
    return {"status": "ok", "id": doc_id}

def search_memory(query: str, top_k: int = 1):
    embedding = get_fireworks_embedding(query)
    if embedding is None:
        return []

    results = collection.query(query_embeddings=[embedding], n_results=top_k)
    hits = []
    for meta in results["metadatas"][0]:
        hits.append({"query": meta.get("query"), "response": meta.get("response")})
    return hits

def get_all_memory():
    return collection.get()
