from typing import Any, Dict, List

from elasticsearch import Elasticsearch

if __package__:
    from .settings import Settings
else:  # Support `uvicorn main:app` from inside api/ and Docker.
    from settings import Settings

settings = Settings()


class SearchService:
    """Elasticsearch 관련 기능을 캡슐화한 서비스 클래스"""

    INDEX_NAME = "dashboard_items"

    def __init__(self) -> None:
        self.es = Elasticsearch(f"http://{settings.es_host}:{settings.es_port}")
        self._ensure_index()

    def _ensure_index(self) -> None:
        """인덱스가 없으면 한국어 Nori와 영어 분석기를 설정한다."""
        if self.es.indices.exists(index=self.INDEX_NAME):
            return

        self.es.indices.create(
            index=self.INDEX_NAME,
            body={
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
                        "title": {
                            "type": "text",
                            "analyzer": "korean",
                            "fields": {"en": {"type": "text", "analyzer": "english"}},
                        },
                        "description": {
                            "type": "text",
                            "analyzer": "korean",
                            "fields": {"en": {"type": "text", "analyzer": "english"}},
                        },
                        "image_path": {"type": "keyword"},
                        "created_at": {"type": "date"},
                    }
                },
            },
        )

    def index_item(self, item_id: int, doc: Dict[str, Any]) -> None:
        """문서를 Elasticsearch에 색인한다."""
        self.es.index(index=self.INDEX_NAME, id=item_id, document=doc)

    def search_items(self, query: str) -> List[Dict[str, Any]]:
        """제목과 설명을 검색해 결과 문서 목록을 반환한다."""
        result = self.es.search(
            index=self.INDEX_NAME,
            query={
                "multi_match": {
                    "query": query,
                    "fields": ["title", "description", "title.en", "description.en"],
                }
            },
        )
        return result.get("hits", {}).get("hits", [])

    def close(self) -> None:
        self.es.close()
