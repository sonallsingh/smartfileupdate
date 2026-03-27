from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import files, analysis, graph, recommendations, security

app = FastAPI(
    title="AI-Driven Intent-Aware Smart File Sharing System",
    description="Datathon Prototype - AI File Sharing with Knowledge Graph",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(files.router, prefix="/api/files", tags=["Files"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["NLP Analysis"])
app.include_router(graph.router, prefix="/api/graph", tags=["Knowledge Graph"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["Recommendations"])
app.include_router(security.router, prefix="/api/security", tags=["Security"])

@app.get("/")
def root():
    return {"message": "Smart File Sharing System API is running"}

@app.get("/api/health")
def health():
    return {"status": "ok", "modules": ["upload", "nlp", "graph", "recommendations", "security"]}
