# Docker 통합 설계 대시보드

FastAPI 게시판을 Docker Compose로 실행하는 실습 프로젝트입니다. 게시글과 이미지를 MySQL에 저장하고, Elasticsearch로 제목·설명을 검색하며, Redis가 검색 결과를 15초 동안 캐시합니다. Nginx가 정적 프런트엔드를 제공합니다.

## 구성

| 서비스 | 로컬 주소 | 역할 |
| --- | --- | --- |
| Frontend (Nginx) | <http://localhost:3000> | 게시글 등록 및 검색 화면 |
| API (FastAPI) | <http://localhost:8000/docs> | 게시글·검색 REST API |
| Elasticsearch | <http://localhost:9200> | 한국어 형태소 기반 검색 (Nori) |
| MySQL | `localhost:3306` | 게시글 저장 |
| Redis | `localhost:6379` | 검색 결과 캐시 |

## 실행

1. Docker Desktop을 실행합니다.
2. 프로젝트 루트에서 `.env.example`을 복사해 `.env`를 만들고 로컬 개발용 비밀번호를 설정합니다. `.env`는 Git에서 제외됩니다.
3. 전체 서비스를 빌드하고 실행합니다.

```bash
cp .env.example .env
docker compose up --build -d
```

Elasticsearch 이미지는 `analysis-nori` 플러그인을 포함해 빌드됩니다. 첫 실행은 플러그인 및 API 의존성을 내려받느라 시간이 걸릴 수 있습니다.

## 사용

- `http://localhost:3000`에서 제목, 설명, 선택 이미지로 게시글을 등록합니다.
- **전체 보기**는 MySQL에 저장된 게시글을 최신순으로 불러옵니다.
- 검색어를 입력하면 Elasticsearch가 제목과 설명을 관련도 순으로 반환합니다.
- 같은 검색어의 결과는 Redis에 15초 동안 저장됩니다.
- 게시글은 `mysql_data`, 검색 인덱스는 `es_data` Docker 볼륨에 보존됩니다. 업로드 이미지는 `api/uploads/`에 저장됩니다.

```bash
docker compose ps
docker compose logs -f api
docker compose down
```

`docker compose down -v`는 데이터 볼륨까지 삭제하므로 주의하세요.

## API 예시

```bash
curl -X POST http://localhost:8000/items \
  -F 'title=안녕하세요' \
  -F 'description=도커 통합 설계 실습'

curl 'http://localhost:8000/search?query=도커'
```

## 테스트

프로젝트 의존성을 설치한 뒤 `cd api && python -m pytest -vv tests/`로 실행합니다. 테스트는 Docker 서비스가 실행 중이어야 합니다.

## 보안 메모

`.env.example` 값은 로컬 실습 전용입니다. 실제 비밀번호나 운영용 자격 증명을 저장소에 올리지 마세요. Docker Compose 포트는 로컬 개발을 위해 호스트에 노출됩니다.

## License

MIT License. See [LICENSE](LICENSE).
