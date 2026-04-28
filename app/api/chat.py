from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.schemas import ChatRequest
from app.services.vector_db import search_relevant_context
from app.services.llm import get_llm_answer
from app.services.youtube import extract_video_id
from app.core.security import supabase

router = APIRouter()
security = HTTPBearer()

@router.post("/chat")
async def chat_with_video(
    data: ChatRequest, 
    auth: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        # 1. User Validation
        token = auth.credentials
        user_res = supabase.auth.get_user(token)
        
        # Safety check: ensures user exists in the response
        if not user_res or not user_res.user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
            
        user_id = user_res.user.id

        # 2. Namespace Extraction
        vid = extract_video_id(data.video_url)

        # 3. RAG Logic: Search + LLM
        context = search_relevant_context(data.query, vid)
        
        if not context:
            return {"answer": "I couldn't find any information about that in this video.", "context_used": ""}

        llm_response = get_llm_answer(data.query, context)

        # 4. Database Logging
        # I include the context text for my Supabase history
        supabase.table("chat_table").insert({
            "user_id": user_id,
            "input_query": data.query,
            "response_text": llm_response["text"],
            "input_tokens": llm_response["input_tokens"],
            "output_tokens": llm_response["output_tokens"],
            "context": context  # Storing what was retrieved
        }).execute()

        # 5. Return complete response
        return {
            "answer": llm_response["text"],
            "context_used": context,
            "usage": {
                "prompt_tokens": llm_response["input_tokens"],
                "completion_tokens": llm_response["output_tokens"]
            }
        }

    except Exception as e:
        # Log the error to our terminal for debugging
        print(f"DEBUG: Chat Exception -> {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chat Error: {str(e)}")
