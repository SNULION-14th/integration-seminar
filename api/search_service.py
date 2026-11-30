from elasticsearch import Elasticsearch


class SearchService:
    """Small synchronous Elasticsearch client used through FastAPI's thread pool."""

    index_name = "dashboard_items"

    def __init__(self, url: str):
        self.client = Elasticsearch(url, request_timeout=10, retry_on_timeout=True)
        self._ensure_index()

    def _ensure_index(self) -> None:
        if self.client.indices.exists(index=self.index_name):
            return

        mapping = {
            "settings": {
                "analysis": {
                    "analyzer": {
                        "korean": {
                            "type": "custom",
                            "tokenizer": "nori_tokenizer",
                            "filter": ["lowercase"],
                        }
                    }
                }
            },
            "mappings": {
                "properties": {
                    "title": {"type": "text", "analyzer": "korean"},
                    "description": {"type": "text", "analyzer": "korean"},
                    "image_path": {"type": "keyword"},
                    "created_at": {"type": "date"},
                }
            },
        }
        try:
            self.client.indices.create(index=self.index_name, body=mapping)
        except Exception:
            # Keep local non-Nori Elasticsearch installations usable as well.
            mapping["settings"]["analysis"]["analyzer"]["korean"] = {
                "type": "standard"
            }
            self.client.indices.create(index=self.index_name, body=mapping)

    def index_item(self, item_id: int, document: dict) -> None:
        self.client.index(
            index=self.index_name,
            id=item_id,
            document=document,
            refresh="wait_for",
        )

    def search_items(self, query: str) -> list[dict]:
        response = self.client.search(
            index=self.index_name,
            size=100,
            query={
                "multi_match": {
                    "query": query,
                    "fields": ["title^3", "description"],
                    "type": "best_fields",
                    "fuzziness": "AUTO",
                }
            },
            sort=[{"_score": "desc"}, {"created_at": "desc"}],
        )
        return response["hits"]["hits"]

    def close(self) -> None:
        self.client.close()
