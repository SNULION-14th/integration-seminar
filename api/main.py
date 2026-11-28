from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

if __package__:
    from .lifespan import lifespan
    from .routes import items, search
else:  # Support `uvicorn main:app` from inside api/ and Docker.
    from lifespan import lifespan
    from routes import items, search

app = FastAPI(lifespan=lifespan)


@app.get("/", include_in_schema=False)
async def root():
    return {
        "message": "Dashboard API is running",
        "docs": "/docs",
        "items": "/items/",
    }


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

app.include_router(items.router, prefix="/items", tags=["items"])
app.include_router(search.router, prefix="/search", tags=["search"])
