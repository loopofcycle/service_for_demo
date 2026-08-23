from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routers import tenders


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Tender Service",
    description="Сервис управления тендерами и историей изменения статусов",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(tenders.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
