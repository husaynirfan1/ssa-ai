from fastapi import APIRouter, UploadFile, File

router = APIRouter(prefix="/upload", tags=["Upload"])

@router.post("/manual")
async def upload_manual(file: UploadFile = File(...)):
    return {"status": "success", "filename": file.filename}

@router.post("/logs")
async def upload_logs(file: UploadFile = File(...)):
    return {"status": "success", "filename": file.filename}
