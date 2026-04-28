from fastapi import HTTPException
from app.core.security import embed_model, pinecone_index

def process_and_upsert(transcript_data: list, video_id: str):
    """Groups tiny snippets into larger chunks, embeds them, and stores in Pinecone."""
    
    if embed_model is None or pinecone_index is None:
        raise HTTPException(status_code=503, detail="AI services not reachable.")

    # 1. Group small snippets (combine every 10 fragments into 1 chunk)
    # This ensures the AI gets meaningful context, not just half-sentences.
    chunk_size = 10 
    grouped_data = []
    
    for i in range(0, len(transcript_data), chunk_size):
        batch = transcript_data[i : i + chunk_size]
        combined_text = " ".join([item['text'] for item in batch])
        start_time = batch[0]['start']  # Capture the start time of the first snippet in chunk
        grouped_data.append({"text": combined_text, "start": start_time})

    texts = [item['text'] for item in grouped_data]
    start_times = [item['start'] for item in grouped_data]
    
    # 2. Generate Embeddings
    try:
        embeddings = list(embed_model.embed(texts))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding failed: {str(e)}")
    
    # 3. Build Vectors
    vectors = []
    for i, (text, time, emb) in enumerate(zip(texts, start_times, embeddings)):
        vectors.append({
            "id": f"{video_id}_{i}",
            "values": emb.tolist(),
            "metadata": {
                "text": text, 
                "video_id": video_id,
                "start_time": float(time)
            }
        })
    
    # 4. Upsert (using namespaces to isolate videos)
    pinecone_index.upsert(vectors=vectors, namespace=video_id)
    
    return len(vectors)

def search_relevant_context(query: str, video_id: str, top_k: int = 5):
    """Searches Pinecone and returns text with associated timestamps."""
    
    if embed_model is None or pinecone_index is None:
        return "" 

    query_vector = list(embed_model.embed([query]))[0].tolist()
    
    search_res = pinecone_index.query(
        vector=query_vector, 
        top_k=top_k, # Increased slightly for better depth
        include_metadata=True,
        namespace=video_id
    )
    
    context_parts = []
    for match in search_res.matches:
        if 'text' in match.metadata:
            text = match.metadata['text']
            time = match.metadata.get('start_time', 0)
            minutes = int(time // 60)
            seconds = int(time % 60)
            timestamp = f"[{minutes:02d}:{seconds:02d}]"
            context_parts.append(f"{timestamp} {text}")
    
    return "\n".join(context_parts)
