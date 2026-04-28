# YouTube Video Intelligence (RAG AI)

A production-ready Retrieval-Augmented Generation (RAG) system designed to index and query YouTube video content using natural language.

## System Architecture
- **Backend**: FastAPI (Python 3.11)
- **Frontend**: Streamlit
- **Search**: Vector Similarity Search via Pinecone
- **Inference**: Groq (Llama 3.3 70B)
- **Authentication**: Supabase Auth

## Key Features
- **Temporal Indexing**: Context retrieval includes precise timestamps for source verification.
- **Robust Transcription**: Automated fetching with fallback logic for multi-language support.
- **Containerization**: Fully orchestrated using Docker and Docker Compose.

## Prerequisites
- Docker and Docker Compose installed.
- API keys for Supabase, Pinecone, and Groq.

## Getting Started
1. Clone the repository.
2. Navigate to the `config/` directory.
3. Create a `.env` file based on `.env.example` and populate with your credentials.
4. Execute the system:
   ```bash
   docker compose up --build
   ```
5. Access the application at http://localhost:8501
