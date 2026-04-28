import os
from supabase import create_client, Client
from pinecone import Pinecone
from groq import Groq
from fastembed import TextEmbedding
from app.core.config import get_settings

settings = get_settings()

# 1. Initialize Supabase
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)

# 2. Initialize Pinecone
try:
    pc = Pinecone(api_key=settings.PINECONE_API_KEY)
    pinecone_index = pc.Index(settings.PINECONE_INDEX_NAME)
except Exception as e:
    pinecone_index = None
    print(f"Pinecone Connection Error: {e}")

# 3. Initialize Groq
groq_client = Groq(api_key=settings.GROQ_API_KEY)

# 4. Initialize FastEmbed Model
try:
    embed_model = TextEmbedding() 
    print("FastEmbed Model Loaded Successfully")
except Exception as e:
    embed_model = None
    print(f"Model Load Error: {e}")
