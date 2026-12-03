# Dashboard with Docker

## yeriel 세미나 실습

노션 실습 원문: https://thundering-jaguar-48f.notion.site/9-3aaefa0c0d948039af75ea181d979140

`yeriel`은 세미나 실습 브랜치이며, `yeriel-hw`에서 필수 과제를 수행한다.
FastAPI·MySQL·Elasticsearch(Nori)·Redis·Nginx 및 pytest·GitHub Actions로 구성했다.
기본 브랜치에 빠진 실습 코드는 같은 저장소의 세미나 완료 코드
`soonhyung` (`27fc5c0`)를 기반으로 한다.

새 환경에서는 `.env.example`을 `.env`로 복사하고 로컬 비밀번호를 설정한 후 실행한다.

```bash
docker compose -p week9-homework up -d --build
```

화면: http://localhost:3000 / API 문서: http://localhost:8000/docs

포트는 로컬에만 바인딩하고 업로드 파일은 `uploads_data` Docker 볼륨에 보존한다.
`.env`는 Git에 포함하지 않는다.

## 9주차 필수 과제 (`yeriel-hw` → `yeriel`)

- `frontend/main.js` 최상단에 alert 및 키 입력 console.log XSS 실습 문자열 2개를 주석으로 기록했다.
- 제목, 설명, 오류 메시지는 `textContent`와 DOM 생성 API로 출력한다.
- 이미지는 uploads 아래의 허용된 래스터 이미지 파일명만 렌더링한다.
- **전체보기** 버튼은 `GET /items/`를 호출한다. API는 Elasticsearch·Redis를
  거치지 않고 MySQL에서 `created_at DESC, id DESC` 순으로 전체 게시글을 조회한다.
- 정렬·빈 목록·검색 서비스 없는 DB 조회 및 XSS·오류 출력 회귀 테스트를 추가했다.

검증: pytest 15개 및 프론트엔드 보안·조회 테스트 3개 통과.
Docker 실행 후 브라우저에서 등록 → 최신순 전체보기 → 검색과 XSS 안전 출력을 확인했다.

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
(cd api && DB_USER=test_user DB_PASSWORD=test_password DB_NAME=test_db REDIS_PASSWORD=test_password ../.venv/bin/python -m pytest -q tests/)
(cd frontend && npm ci && npm test)
```

Elasticsearch 비밀번호와 영어 분석 관련 선택 과제는 포함하지 않았다.

## 홈 화면

<p align="left">
  <img src="https://github.com/user-attachments/assets/2f2d7546-f2a3-4dee-a7b0-450d8ad8f8e0" width="500">
</p>

이 프로젝트는 다음 기술 스택을 한 번에 체험할 수 있도록 구성되었습니다.

- Python FastAPI
- MySQL 8.0 (DB: `dashboard_db`, 비밀번호 `password`)
- Elasticsearch 8.9
- Redis 7 (캐싱)
- Dockerfile(커스텀 이미지) + 외부 이미지(mysql, elasticsearch, redis)
- Docker Compose
- Ubuntu 기반 컨테이너
- 외부에서 접근할 수 있는 4개 포트
  - 8000: Dashboard REST API
  - 9200: Elasticsearch REST API
  - 3000: 정적 프런트엔드 (Nginx)
  - 6379: Redis

## 구조

```
dashboard/
├── api/                  # 백엔드 서비스
│   ├── main.py          # FastAPI 애플리케이션
│   ├── models.py        # 데이터베이스 모델
│   ├── schemas.py       # API 스키마
│   ├── search_service.py # 검색 서비스
│   ├── tests/           # 테스트 코드
│   └── uploads/         # 파일 업로드 저장소
├── frontend/            # 프론트엔드 서비스
│   ├── index.html
│   ├── main.js
│   └── styles.css
├── k8s/                 # Kubernetes 설정
│   ├── api-deployment-service.yaml      # API 서버 배포 설정
│   ├── elasticsearch-deployment.yaml     # Elasticsearch 배포 설정
│   ├── es-nori.Dockerfile               # Elasticsearch Nori 분석기 이미지
│   ├── frontend-deployment-service.yaml  # 프론트엔드 배포 설정
│   ├── mysql-deployment.yaml            # MySQL 배포 설정
│   └── redis-deployment.yaml            # Redis 배포 설정
└── docker-compose.yml   # 로컬 개발 환경 설정
```

## 사전 준비

- Docker ≥ 20.10
- Docker Compose ≥ v2
- Ensure that port 3306 is not in use

```bash
# Windows
netstat -ano | findstr :3306
taskkill /PID {PID} /F

# MAC
lsof -i :3306
kill -9 {PID}

# Ubuntu
sudo lsof -i :3306
sudo kill -9 {PID}
```

## 실행 방법

```bash
# 프로젝트 루트(dashboard)에서
docker compose up --build -d        # 최초 실행(전체 빌드)

# 코드 수정 후 API 서비스만 빠르게 재배포하고 싶을 때
docker compose up -d --no-deps --build api
```

서비스 확인 (Docker Compose):

- http://localhost:8000/docs – Dashboard REST API 문서
- http://localhost:9200 – Elasticsearch 노드 정보
- http://localhost:3000 – 정적 프런트(아이템 추가/검색 UI)

## 로컬 쿠버네티스(Kind) 배포

로컬 환경에서 [Kind(Kubernetes in Docker)](https://kind.sigs.k8s.io/)를 사용하여 전체 서비스를 배포할 수 있습니다.

### 사전 준비

- [Docker](https://docs.docker.com/get-docker/)
- [kubectl](https://kubernetes.io/docs/tasks/tools/install-kubectl/)
- [Kind](https://kind.sigs.k8s.io/docs/user/quick-start/#installation)

### 배포 명령어

아래 명령어를 프로젝트 루트 디렉토리에서 순서대로 실행합니다.

```bash
kind create cluster

# dashboard-api, dashboard-frontend has to be built first
kind load docker-image dashboard-api:latest
kind load docker-image dashboard-frontend:latest

docker build -t es-nori:latest -f k8s/es-nori.Dockerfile .
kind load docker-image es-nori:latest

kubectl apply -f k8s/mysql-deployment.yaml
kubectl apply -f k8s/elasticsearch-deployment.yaml
kubectl apply -f k8s/redis-deployment.yaml
kubectl apply -f k8s/api-deployment-service.yaml
kubectl apply -f k8s/frontend-deployment-service.yaml

kubectl get pods

kubectl port-forward service/dashboard-api 8000:8000
kubectl port-forward service/dashboard-frontend 8080:80
```

### 서비스 확인 (Kind)

포트 포워딩 명령을 수행한 뒤에는 다음 주소로 접근합니다.

- `http://localhost:8000/docs` – Dashboard REST API 문서
- `http://localhost:8080` – 프런트엔드 UI (포트포워딩에서 8080 → 80)

## Front / Back 구성

### Front-end (Nginx 정적 서버)

- 경로: `frontend/`
- 이미지: `nginx:alpine`
- 포트 매핑: `3000:80`
  - `3000` (호스트) → `80` (컨테이너)  
    즉, 브라우저에서 `http://localhost:3000` 요청 시 컨테이너 내부 Nginx(80번 포트)에 전달되어 정적 페이지를 반환
- 주요 파일
  - `index.html` : 기본 페이지 (폼 + 결과 렌더링)
  - `styles.css` : UI 스타일
  - `main.js` : API 호출 및 동적 렌더링 로직
  - `favicon.ico`: 파비콘
- 제공 기능
  1. 대시보드 아이템 등록(제목, 설명, 이미지 업로드)
  2. 아이템 검색 및 결과 카드 렌더링

### Back-end (FastAPI)

- 경로: `api/`
- 주요 엔드포인트
  - `POST /items` : multipart/form-data 로 아이템 생성 (이미지 업로드 포함)
  - `GET /search` : Elasticsearch 기반 아이템 검색
    - Redis 캐시 사용 (ex=15s)
  - Swagger UI : `http://localhost:8000/docs`
- 내부 구성
  - MySQL 8.0 (`dashboard_db`, 비밀번호 `password`)
  - Elasticsearch 8.x (`dashboard_items` 인덱스)
  - Redis 7 (`캐시`)

### 사용 예시 (CLI)

<p>1. 이미지 없이 아이템 추가</p>

```bash
curl -X POST "http://localhost:8000/items" \
     -F "title=Hello" \
     -F "description=No image"
```

<p>2. 이미지 포함 아이템 추가</p>

```bash
curl -X POST "http://localhost:8000/items" \
     -F "title=With image" \
     -F "description=Sample" \
     -F "image=@/absolute/path/to/file.png"
```

<p>3. 검색</p>

```bash
curl "http://localhost:8000/search?q=Hello"
```

브라우저에서 http://localhost:3000 을 열어 dashboard ui로 기능을 테스트할 수 있습니다.

## 데이터 보존

- `mysql_data` 볼륨: MySQL 데이터
- `es_data` 볼륨: Elasticsearch 데이터
- `uploads_data` 볼륨: 업로드 이미지 파일을 `/app/uploads`에 보존

## Redis 캐싱

이 프로젝트는 검색 속도 향상을 위해 **Redis**를 캐시 계층으로 사용합니다. 주요 구성은 다음과 같습니다.

| 항목       | 값                                                         |
| ---------- | ---------------------------------------------------------- |
| 이미지     | `redis:7-alpine`                                           |
| Max Memory | `64mb` (`--maxmemory 64mb --maxmemory-policy allkeys-lru`) |
| 기본 TTL   | `15초` (`/search` 엔드포인트 결과)                         |

Docker Compose 환경에서는 `docker-compose.yml` 의 `redis` 서비스가 자동으로 돌아갑니다. 메모리 제한, 제거 정책 등은 `command` 인수로 지정되어 있습니다.

```yaml
redis:
  image: redis:7-alpine
  command: >
    redis-server --maxmemory 64mb --maxmemory-policy allkeys-lru
  ports:
    - "6379:6379"
```

### 캐시 동작

1. 클라이언트가 `GET /search?q=키워드` 호출
2. FastAPI 가 `search:{q}` 키로 Redis에서 먼저 조회
3. **HIT** ➜ 직렬화된(orjson) 결과를 반환 (평균 <1 ms)
4. **MISS** ➜ Elasticsearch 질의 → 결과를 Redis에 `ex=15`(15초)로 저장 후 응답

## 테스트 실행

pytest 기반 단위 테스트가 포함되어 있습니다.

```bash
pip install -r requirements.txt
cd api && python -m pytest -vv tests/
```

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.
