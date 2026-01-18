from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.config import get_settings
from app.routers import search, products, events, chat

settings = get_settings()

app = FastAPI(
    title="Multimodal Fashion AI",
    description="AI-powered fashion product search and style assistant",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(search.router)
app.include_router(products.router)
app.include_router(events.router)
app.include_router(chat.router)

# Serve static files (product images) if data directory exists.
# Prefer the sample dataset path created by scripts/download_data.py.
candidate_image_dirs = [
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample", "images"),
    os.path.join(os.path.dirname(__file__), "..", "..", "data", "images"),
]

for image_dir in candidate_image_dirs:
    if os.path.exists(image_dir):
        app.mount("/images", StaticFiles(directory=image_dir), name="images")
        break


@app.get("/")
async def root():
    return {
        "message": "Multimodal Fashion AI API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
