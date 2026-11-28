import orjson
from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

if __package__ == "api.routes":
    from ..schemas import DashboardItemResponse, SearchResults
else:  # Support top-level imports from api/ and the Docker image.
    from schemas import DashboardItemResponse, SearchResults

router = APIRouter()


@router.get("/", response_model=SearchResults, status_code=200)
async def search_items(query: str, request: Request):
    """Elasticsearch에서 아이템을 검색하고 Redis에 15초간 캐시한다."""
    cache_key = f"search:{query}"
    redis_client = getattr(request.app.state, "redis", None)

    if redis_client is not None:
        try:
            cached = await redis_client.get(cache_key)
        except Exception:
            cached = None
        if cached:
            try:
                cached_items = orjson.loads(cached)
                return SearchResults(
                    results=[DashboardItemResponse(**item) for item in cached_items]
                )
            except Exception:
                pass

    try:
        result = await run_in_threadpool(request.app.state.search.search_items, query)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error

    hits = [
        DashboardItemResponse(**hit.get("_source", {}), id=int(hit.get("_id", 0)))
        for hit in result
    ]

    if redis_client is not None:
        try:
            await redis_client.set(
                cache_key,
                orjson.dumps([item.model_dump(mode="python") for item in hits]),
                ex=15,
            )
        except Exception:
            pass

    return SearchResults(results=hits)
