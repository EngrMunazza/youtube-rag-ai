from app.core.security import groq_client
from app.core.config import get_settings

settings = get_settings()

def get_llm_answer(query: str, context: str):
    """Generates an answer using the Groq Llama 3 model."""
    
    chat_completion = groq_client.chat.completions.create(
        messages=[
            {
                "role": "system", 
                "content": f"Answer the user query based ONLY on this context: {context}. If the answer is not in the context, say you don't know."
            },
            {"role": "user", "content": query},
        ],
        model=settings.LLM_MODEL,
    )
    
    #Added [0] to choices
    return {
        "text": chat_completion.choices[0].message.content,
        "input_tokens": chat_completion.usage.prompt_tokens,
        "output_tokens": chat_completion.usage.completion_tokens
    }
