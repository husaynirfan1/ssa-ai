# app/routers/query.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Callable, Dict, Union

# Fireworks LLM client
from app.services.fireworks_api import query_fireworks

# Import agent handler functions
from app.routers.agents import (
    motion_agent,
    visual_agent,
    compute_agent,
    interface_agent,
)

# Memory DB interface
from app.services.memory_db import search_memory, store_memory_entry
from app.routers import memory  # <-- import your memory router

router = APIRouter(prefix="/query", tags=["Orchestrator"])

# ----------------------------
# Request / Response Schemas
# ----------------------------
class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    agent: str
    response: str


# ----------------------------
# Orchestrator System Prompt
# ----------------------------
ORCHESTRATOR_PROMPT = """
You are the Orchestrator Agent for the AW139 S3000 Full Flight Simulator Support Assistant.
Given the user's query, respond with ONLY ONE of these exact tokens (no extra text):
"motion", "visual", "compute", "interface", or "memory".
Choose the subsystem that is most appropriate to handle the request.
If uncertain, respond "memory".
"""

# ----------------------------
# Memory handler (internal)
# ----------------------------
def memory_handler(query: str) -> str:
    """Search existing memory and optionally generate new entry."""
    results = search_memory(query)
    if results:
        return results[0]["response"]

    # If no memory match, query Fireworks LLM to generate an answer
    llm_response = query_fireworks(
        prompt=query,
        system_prompt="You are the memory agent. Provide clear and factual responses for simulator-related topics."
    )

    # Store new memory entry
    store_memory_entry(query, llm_response)

    return llm_response


# ----------------------------
# Agent Map
# ----------------------------
AGENT_MAP: Dict[str, Callable[[str], Union[str, None]]] = {
    "motion": motion_agent.handle_query_text,
    "visual": visual_agent.handle_query_text,
    "compute": compute_agent.handle_query_text,
    "interface": interface_agent.handle_query_text,
    "memory": memory_handler,
}


# ----------------------------
# Orchestrator Endpoint
# ----------------------------
@router.post("/", response_model=QueryResponse)
async def orchestrator(payload: QueryRequest):
    try:
        # Step 0: Check if we already have a memory match
        memory_hit = search_memory(payload.query)
        if memory_hit:
            # Extract the response string from the first result
            response_text = memory_hit[0]["response"]
            return QueryResponse(agent="memory", response=response_text)

        # Step 1: Ask LLM which agent to route to
        decision_raw = query_fireworks(
            prompt=payload.query,
            system_prompt=ORCHESTRATOR_PROMPT
        )

        decision = decision_raw.strip().lower()
        for token in ["motion", "visual", "compute", "interface", "memory"]:
            if token in decision.split():
                selected = token
                break
        else:
            selected = "memory"

        # Step 2: Get handler
        handler = AGENT_MAP.get(selected)
        if handler is None:
            raise HTTPException(status_code=500, detail=f"No handler for agent '{selected}'")

        # Step 3: Execute handler
        result = handler(payload.query)
        if hasattr(result, "__await__"):
            result = await result

        # Step 4: Save new memory for future recall
        store_memory_entry(payload.query, result)

        return QueryResponse(agent=selected, response=result)

    except Exception as exc:
        print(f"[Orchestrator] error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))
