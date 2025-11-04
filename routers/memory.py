# app/routers/memory.py
from fastapi import APIRouter, HTTPException
from app.models.schema import QueryRequest, QueryResponse, MemorySaveRequest
from app.services.memory_db import search_memory, store_memory_entry

router = APIRouter(prefix="/agent/memory", tags=["Memory Agent"])

async def handle_query_text(text: str) -> str:
    """
    Handles memory-related queries.
    This is called directly by the Orchestrator (query.py) when
    the Orchestrator decides the request should be routed to the Memory Agent.
    """
    try:
        # 1) Search existing memory entries
        results = search_memory(text)
        
        # 2) If nothing found, store query for future learning
        if not results:
            store_memory_entry(text, "New query stored for later reference")
            return (
                "No matching memory found. "
                "The query has been stored for context enrichment."
            )
        
        # 3) Return formatted search results - MUST BE A STRING
        formatted_parts = []
        for r in results:
            query_text = r.get('query', 'N/A')
            response_text = r.get('response', 'N/A')
            formatted_parts.append(f"**Query:** {query_text}\n**Response:** {response_text}")
        
        formatted = "\n\n".join(formatted_parts)
        return f"Found relevant memory entries:\n\n{formatted}"
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Memory Agent error: {str(e)}")

@router.post("/query", response_model=QueryResponse)
async def handle_memory_query(payload: QueryRequest):
    try:
        results = search_memory(payload.query)
        
        if not results:
            return QueryResponse(agent="memory", response="No relevant memory found.")
        
        # Combine multiple hits into readable text
        formatted_parts = []
        for r in results:
            query_text = r.get('query', 'N/A')
            response_text = r.get('response', 'N/A')
            formatted_parts.append(f"**Query:** {query_text}\n**Response:** {response_text}")
        
        formatted = "\n\n".join(formatted_parts)
        return QueryResponse(agent="memory", response=formatted)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/save")
async def save_memory_entry(payload: dict):
    query = payload.get("query")
    response = payload.get("response")
    
    if not query or not response:
        raise HTTPException(status_code=400, detail="Both 'query' and 'response' are required")
    
    return store_memory_entry(query, response)

@router.get("/all")
async def get_all_memory():
    from app.services.memory_db import get_all_memory
    return get_all_memory()