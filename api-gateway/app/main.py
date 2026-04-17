from fastapi import FastAPI
from app.routes import router

app = FastAPI(
    title="API Gateway",
    description="Punto de entrada único para todos los microservicios",
    version="1.0.0",
)

app.include_router(router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "api-gateway"}