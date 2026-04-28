import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, ingest, chat
from fastapi.openapi.models import HTTPBearer

# Define security for Swagger UI
security_scheme = {
    "BearerAuth": {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }
}

app = FastAPI(
    title="YouTube RAG AI Project",
    swagger_ui_parameters={"persistAuthorization": True} # Keeps you logged in
)

# Add the security scheme to OpenAPI docs
app.openapi_schema = None 
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = uvicorn.config.Config(app).app.openapi() # Getting default schema
    openapi_schema["components"]["securitySchemes"] = security_scheme
    app.openapi_schema = openapi_schema
    return app.openapi_schema

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(ingest.router, prefix="/api", tags=["Ingestion"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])

@app.get("/")
def health_check():
    return {"status": "online", "message": "YouTube RAG API is running"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8001, reload=True)
