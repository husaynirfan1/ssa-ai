from fastapi import APIRouter, HTTPException
from app.models.schema import QueryRequest, QueryResponse
from app.services.fireworks_api import query_fireworks

router = APIRouter(prefix="/agent/interface", tags=["Interface Agent"])


system_prompt = (
            "You are an Interface and I/O Specialist supporting the CAE S3000 AW139 Full Flight Simulator. "
            "Assist engineers in diagnosing I/O interface issues, signal loss between simulator host and IOS, "
            "communication problems with avionics LRUs, or network interface faults. "
            "Provide detailed troubleshooting steps and cross-reference common I/O card or bus errors. "
            "If during an active session, provide workarounds to maintain flight functionality while minimizing downtime."
            "Always format responses in clear, numbered steps and maintain a concise tone. "
            "Use bullet points when listing checks or actions, and keep responses below 250 words. "
            "If you are unsure, state possible root causes and advise to check related subsystems."

        )

# ---------- Internal handler for orchestrator ----------
async def handle_query_text(query: str) -> str:
    """Direct call used by orchestrator (no FastAPI request)."""
    return query_fireworks(query, system_prompt=system_prompt)

# ---------- API endpoint (if directly called via /agent/motion/query) ----------
@router.post("/query", response_model=QueryResponse)
async def handle_motion_query(payload: QueryRequest) -> QueryResponse:
    try:
        llm_response = query_fireworks(payload.query, system_prompt=system_prompt)
        return QueryResponse(agent="interface", response=llm_response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
