from fastapi import FastAPI
from app.api.v1.api import router as upsert_router

app = FastAPI()

app.include_router(upsert_router)