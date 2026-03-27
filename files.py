"""
Files Router
POST /api/files/upload  - Upload + full pipeline
GET  /api/files/        - List all files
GET  /api/files/{id}    - Get single file metadata
"""
import uuid
import io
from fastapi import APIRouter, UploadFile, File, HTTPException
from services.database import mongo_db, s3_storage
from services.nlp_service import analyze_text
from services.graph_service import add_file_to_graph
from services.recommendation_service import recommend_users
from services.security_service import record_access

router = APIRouter()

BUCKET = "smart-files-bucket"


def _extract_text(content: bytes, filename: str) -> str:
    """Extract text from uploaded bytes. Extend with PyPDF2 for real PDFs."""
    try:
        return content.decode("utf-8", errors="ignore")
    except Exception:
        return f"[Binary file: {filename} – text extraction not supported in mock mode]"


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Full pipeline:
    1. Read file bytes
    2. Simulate S3 upload
    3. Extract text
    4. NLP analysis
    5. Build knowledge graph
    6. Generate recommendations
    7. Store metadata in MongoDB
    """
    content = await file.read()
    file_id = str(uuid.uuid4())
    s3_key = f"uploads/{file_id}/{file.filename}"

    # 1. Simulate S3 storage
    s3_url = s3_storage.upload_file(content, BUCKET, s3_key)

    # 2. Extract text
    text = _extract_text(content, file.filename)

    # 3. NLP Analysis
    analysis = analyze_text(text)

    # 4. Build Knowledge Graph
    add_file_to_graph(
        file_id=file_id,
        filename=file.filename,
        keywords=analysis["keywords"],
        intent=analysis["intent"],
    )

    # 5. Recommendations
    recommended_users = recommend_users(
        keywords=analysis["keywords"],
        intent=analysis["intent"],
    )

    # 6. Persist metadata to MongoDB
    doc = {
        "file_id": file_id,
        "filename": file.filename,
        "s3_url": s3_url,
        "size_bytes": len(content),
        "content_type": file.content_type,
        "keywords": analysis["keywords"],
        "intent": analysis["intent"],
        "confidence": analysis["confidence"],
        "summary": analysis["summary"],
        "word_count": analysis["word_count"],
        "recommended_users": recommended_users,
        "spacy_used": analysis["spacy_used"],
    }
    mongo_db.insert_file(doc)

    # Step: Monitor Activity (security module starts tracking after Store)
    # This logs the uploader's initial access without triggering suspicious alerts.
    record_access(file_id, user_id="uploader_demo")

    return {
        "success": True,
        "file_id": file_id,
        "filename": file.filename,
        "s3_url": s3_url,
        "analysis": {
            "keywords": analysis["keywords"],
            "intent": analysis["intent"],
            "confidence": analysis["confidence"],
            "summary": analysis["summary"],
            "word_count": analysis["word_count"],
        },
        "recommended_users": recommended_users,
        "message": "File uploaded and processed successfully",
    }


@router.get("/")
def list_files():
    files = mongo_db.get_all_files()
    return {"files": files, "total": len(files)}


@router.get("/{file_id}")
def get_file(file_id: str):
    doc = mongo_db.get_file(file_id)
    if not doc:
        raise HTTPException(status_code=404, detail="File not found")
    return doc
