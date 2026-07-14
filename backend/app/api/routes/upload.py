from fastapi import APIRouter, File, UploadFile

from app.models.schemas import UploadResponse
from app.services.paper_ingestion_service import ingest_paper

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)) -> UploadResponse:
    return await ingest_paper(file)

