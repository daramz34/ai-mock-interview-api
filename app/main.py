from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import interviews
from app.database import create_tables



app = FastAPI(
    title="AI Interview Pratice API",
    description="AI-powered interview preparation platform using Gemini API",
    version="0.1.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    print("🚀 Starting Interview Prep API...")
    create_tables()
    print("✓ Database tables created")

app.include_router(interviews.router)

@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "message": "Interview Prep API is running",
        "status": "healthy",
        "version": "0.1.0"
    }

@app.get("/health")
def health():
    """Simple health check."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*50)
    print("Interview Prep API")
    print("="*50)
    print("Starting on http://localhost:8000")
    print("Docs available at http://localhost:8000/docs")
    print("="*50 + "\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )