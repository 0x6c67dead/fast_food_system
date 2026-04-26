from fastapi import FastAPI
from .routers import orders, items, categories
from .database import engine
from .models.base import Base
import asyncio

app = FastAPI(title="Fast Food System API")

# Include Routers
app.include_router(orders.router)
app.include_router(items.router)
app.include_router(categories.router)

@app.on_event("startup")
async def startup():
    # Create tables if they don't exist (Simplification for development)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
async def root():
    return {"message": "Welcome to the Fast Food System API"}
