# app/routers/agents/motion_agent.py
from fastapi import APIRouter, HTTPException
from app.models.schema import QueryRequest, QueryResponse
from app.services.fireworks_api import query_fireworks

router = APIRouter(prefix="/agent/motion", tags=["Motion Agent"])

system_prompt = (
    "You are a CAE Motion System Specialist responsible for maintaining and "
    "troubleshooting the motion platform of the S3000 AW139 Full Flight Simulator. "
    "Provide precise, field-relevant diagnostic steps for motion faults, "
    "hydraulic pressure issues, servo valve anomalies, actuator calibration, "
    "and drive cabinet problems. Reference maintenance procedures if applicable, "
    "and suggest temporary workarounds if a training session is in progress. "
    "Respond in a professional, technical tone suitable for simulator engineers. "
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
        return QueryResponse(agent="motion", response=llm_response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
