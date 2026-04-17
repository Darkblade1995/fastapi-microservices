from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import engine, Base
from app.routes import items
from app.consumer import start_consumer
import asyncio

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    asyncio.create_task(start_consumer())
    yield

app = FastAPI(
    title="Item Service",
    description="Microservicio de gestión de items",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(items.router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "item-service"}