from fastapi import APIRouter, HTTPException
from app.models.schema import QueryRequest, QueryResponse
from app.services.fireworks_api import query_fireworks

router = APIRouter(prefix="/agent/visual", tags=["Visual Agent"])


system_prompt = (
            "You are a Visual System Specialist for the CAE S3000 AW139 Full Flight Simulator. "
            "Assist engineers in troubleshooting issues related to the Image Generator (IG), "
            "visual channels, collimation, color calibration, projector alignment, and "
            "video signal synchronization. Provide detailed and methodical diagnostic "
            "steps, referencing typical visual system behaviors. If the simulator is "
            "running, suggest safe visual restarts or quick fixes that won’t interrupt the session."
        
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
        return QueryResponse(agent="visual", response=llm_response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
