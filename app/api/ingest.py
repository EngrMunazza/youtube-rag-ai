from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.schemas import IngestRequest
from app.services.youtube import extract_video_id, get_transcript_text
from app.services.vector_db import process_and_upsert
from app.core.security import supabase

router = APIRouter()

# Security
security = HTTPBearer()

@router.post("/ingest")
async def ingest_video(
    data: IngestRequest, 
    auth: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        # 1. Validate token
        token = auth.credentials
        user_res = supabase.auth.get_user(token)

        if not user_res or not user_res.user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        # 2. Extract video ID
        video_id = extract_video_id(data.video_url)

        # 3. Get transcript (FIXED FUNCTION)
        transcript_data = get_transcript_text(video_id)

        if not transcript_data:
            raise HTTPException(status_code=400, detail="No transcript available for this video")

        # ✅ 4. Process & store
        chunks_count = process_and_upsert(transcript_data, video_id)

        return {
            "status": "success",
            "video_id": video_id,
            "chunks_processed": chunks_count,
            "message": "Video content indexed successfully with temporal metadata"
        }

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

    except Exception as e:
        print(f"DEBUG: Ingest Error -> {str(e)}")
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")