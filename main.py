from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Routers
from app.routers import query, upload, memory
from app.routers.agents import (
    motion_agent,
    visual_agent,
    interface_agent,
    compute_agent
)

app = FastAPI(
    title="Simulator Support Assistant (SSA)",
    description="Offline AI assistant for CAE S3000 AW139 FFS engineers",
    version="0.1.0"
)

# --- Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Register Routers ---
app.include_router(query.router)
app.include_router(upload.router)
app.include_router(memory.router)
app.include_router(motion_agent.router)
app.include_router(visual_agent.router)
app.include_router(interface_agent.router)
app.include_router(compute_agent.router)

# --- Root Route ---
@app.get("/")
async def root():
    return {"message": "SSA Backend is running"}
