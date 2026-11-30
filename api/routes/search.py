import orjson
from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

from schemas import DashboardItemResponse, SearchResults

router = APIRouter()
CACHE_TTL_SECONDS = 15


@router.get("/", response_model=SearchResults)
async def search_items(query: str, request: Request):
    """Search item titles and descriptions, caching results in Redis for 15 seconds."""
    query = query.strip()
    if not query:
        return SearchResults(results=[])

    redis_client = getattr(request.app.state, "redis", None)
    cache_key = f"search:{query.casefold()}"

    if redis_client is not None:
        try:
            cached = await redis_client.get(cache_key)
            if cached:
                return SearchResults(
                    results=[
                        DashboardItemResponse.model_validate(item)
                        for item in orjson.loads(cached)
                    ]
                )
        except Exception:
            pass

    try:
        raw_hits = await run_in_threadpool(request.app.state.search.search_items, query)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="검색 서비스를 사용할 수 없습니다.") from exc

    results = []
    for hit in raw_hits:
        source = hit.get("_source", {})
        results.append(
            DashboardItemResponse(
                id=int(hit.get("_id", 0)),
                title=source.get("title", ""),
                description=source.get("description"),
                image_path=source.get("image_path"),
                created_at=source["created_at"],
            )
        )

    if redis_client is not None:
        try:
            serialized = orjson.dumps([item.model_dump(mode="json") for item in results])
            await redis_client.set(cache_key, serialized, ex=CACHE_TTL_SECONDS)
        except Exception:
            pass

    return SearchResults(results=results)
