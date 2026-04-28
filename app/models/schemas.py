from pydantic import BaseModel, EmailStr

class UserLogin(BaseModel):
    # Using EmailStr ensures the email format is valid (requires: pip install email-validator)
    email: str 
    password: str

class IngestRequest(BaseModel):
    video_url: str 

class ChatRequest(BaseModel):
    query: str
    #Added video_url so the search knows which namespace to use
    video_url: str 
