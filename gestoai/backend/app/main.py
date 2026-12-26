from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .database import engine, Base
from .routers import auth, predictions

# ⚠️ Crée toutes les tables (users, predictions) au démarrage
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GestoAI API",
    description="Reconnaissance de gestes de la main",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(predictions.router)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "db": "sqlite"}

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Toujours renvoyer du JSON (jamais du HTML) même en cas d'erreur."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Erreur serveur : {str(exc)}"},
    )