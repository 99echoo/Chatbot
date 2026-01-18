# PRD: Multimodal Fashion AI Search & Style Assistant

> **Version**: 1.0
> **Last Updated**: 2026-01-18
> **Author**: Development Team

---

## 1. 개요 (Overview)

### 프로젝트명
**Multimodal Fashion AI** - 멀티모달 상품 검색 + AI 스타일 어시스턴트 데모

### 한 줄 요약
CLIP 기반 이미지/텍스트 멀티모달 검색과 LLM 기반 스타일 어시스턴트를 결합한 패션 이커머스 AI 서비스 프로토타입

### 프로젝트 배경
본 프로젝트는 **무신사 AI Native Engineer JD**의 핵심 요구사항을 충족하는 기술 데모입니다:

| JD 요구사항 | 본 프로젝트 매핑 |
|-------------|-----------------|
| 멀티모달 AI 기술 | CLIP 기반 이미지/텍스트 검색 |
| LLM 기반 서비스 | GPT-4/Claude 스타일 어시스턴트 |
| 에이전트 시스템 | LangChain Tool Agent |
| 다국어 처리 | 한/영 요약 및 번역 |
| 벡터 DB 활용 | pgvector HNSW 인덱스 |

### 목표 및 성공 지표

| 목표 | 성공 지표 |
|------|----------|
| 멀티모달 검색 구현 | 텍스트/이미지 검색 모두 동작 |
| 검색 정확도 확보 | 관련 상품 Top-5 포함률 > 70% |
| 응답 속도 최적화 | p95 검색 응답시간 < 500ms |
| AI 어시스턴트 구현 | 자연어 대화를 통한 상품 추천 가능 |
| 사용자 경험 | 직관적 UI, 모바일 반응형 지원 |

---

## 2. 문제 정의 (Problem Statement)

### 해결하려는 문제

1. **검색 한계**: 키워드 기반 검색은 사용자가 정확한 용어를 몰라도 원하는 상품을 찾기 어려움
2. **이미지 검색 부재**: "이 옷과 비슷한 거 찾아줘" 니즈를 충족하는 서비스 부족
3. **스타일 가이드 부재**: 상품 구매 후 코디 방법을 별도 검색해야 함
4. **언어 장벽**: 해외 상품 정보를 이해하기 어려움

### 타겟 사용자

| 사용자 유형 | 특징 | 주요 니즈 |
|------------|------|----------|
| 패션 초보자 | 스타일에 관심 있지만 전문 지식 부족 | 스타일링 조언, 쉬운 검색 |
| 트렌드세터 | SNS에서 본 아이템을 찾고 싶음 | 이미지 검색, 유사 상품 추천 |
| 글로벌 쇼퍼 | 해외 패션에 관심 | 다국어 정보, 번역 기능 |

### 현재 솔루션의 한계

- 대부분의 패션 이커머스는 **키워드 매칭** 기반 검색
- 이미지 검색 제공 시에도 **정확도 낮음**
- AI 스타일 어시스턴트를 제공하는 서비스 **거의 없음**
- 검색과 채팅 서비스가 **분리**되어 있음

---

## 3. 사용자 시나리오 (User Scenarios)

### 시나리오 1: 텍스트로 상품 검색

```
👤 사용자: "미니멀한 검정 후디 찾아줘"

🔍 시스템:
1. 사용자 쿼리를 CLIP 텍스트 인코더로 임베딩
2. pgvector에서 코사인 유사도 기반 검색
3. 상위 10개 상품 결과 반환

✅ 결과: 검정 후디 관련 상품 목록 표시 (유사도 점수 포함)
```

**User Flow:**
1. 검색창에 자연어 입력
2. 결과 그리드에서 상품 확인
3. 관심 상품 클릭 → 상세 모달
4. 유사 상품 확인 또는 장바구니 추가

### 시나리오 2: 이미지로 유사 상품 찾기

```
👤 사용자: SNS에서 본 재킷 사진 업로드

🔍 시스템:
1. 이미지를 CLIP 이미지 인코더로 임베딩
2. 상품 임베딩과 벡터 유사도 검색
3. 시각적으로 유사한 상품 반환

✅ 결과: 업로드 이미지와 유사한 패션 아이템 목록
```

**User Flow:**
1. 이미지 검색 모드 선택
2. 파일 업로드 또는 드래그 앤 드롭
3. 유사 상품 결과 확인
4. 원하는 상품 선택

### 시나리오 3: AI 어시스턴트와 스타일 상담

```
👤 사용자: "이 청바지에 어울리는 상의 추천해줘"

🤖 AI 어시스턴트:
1. 사용자 메시지 분석
2. search_products_by_text Tool 호출
3. 검색 결과 기반 스타일 조언 생성

✅ 응답: "청바지와 잘 어울리는 화이트 셔츠나
       오버사이즈 티셔츠를 추천드려요.
       [검색 결과 3개 표시]"
```

**User Flow:**
1. 채팅 패널 열기
2. 자연어로 질문 입력
3. AI가 Tool 호출하여 정보 수집
4. 맞춤형 답변과 상품 추천 수신

---

## 4. 기능 요구사항 (Functional Requirements)

### P0 - Must Have (핵심 기능)

| ID | 기능 | 설명 | 상태 |
|----|------|------|------|
| F-001 | 텍스트 검색 | 자연어 쿼리로 상품 검색 | ✅ |
| F-002 | 이미지 검색 | 업로드 이미지로 유사 상품 검색 | ✅ |
| F-003 | 상품 상세 | 상품 정보, 가격, 설명 표시 | ✅ |
| F-004 | 유사 상품 | 선택 상품과 유사한 상품 추천 | ✅ |
| F-005 | 검색 필터 | 카테고리, 색상, 브랜드 필터 | ✅ |

### P1 - Should Have (주요 기능)

| ID | 기능 | 설명 | 상태 |
|----|------|------|------|
| F-101 | AI 채팅 | LLM 기반 스타일 어시스턴트 | ✅ |
| F-102 | 다국어 요약 | 상품 정보 한/영 요약 | ✅ |
| F-103 | 텍스트 번역 | 한/영 양방향 번역 | ✅ |
| F-104 | 스타일링 조언 | 상품별 스타일링 팁 제공 | ✅ |
| F-105 | 이벤트 로깅 | 클릭, 검색, 찜하기 로그 | ✅ |

### P2 - Nice to Have (선택 기능)

| ID | 기능 | 설명 | 상태 |
|----|------|------|------|
| F-201 | 세션 개인화 | 검색/클릭 이력 기반 추천 | 🔄 |
| F-202 | 코디 추천 | 아이템 조합 추천 | 🔄 |
| F-203 | 가격 비교 | 유사 상품 가격 비교 | ⬜ |
| F-204 | 리뷰 요약 | AI 기반 리뷰 요약 | ⬜ |

---

## 5. 비기능 요구사항 (Non-Functional Requirements)

### 성능 (Performance)

| 지표 | 목표 | 측정 방법 |
|------|------|----------|
| 텍스트 검색 응답시간 | p95 < 500ms | 서버 로그 |
| 이미지 검색 응답시간 | p95 < 1000ms | 서버 로그 |
| 채팅 응답시간 | p95 < 3000ms | LLM API 포함 |
| 동시 사용자 | 100명 | 부하 테스트 |
| 상품 DB 규모 | 1,000 ~ 5,000개 | 확장 가능 |

### 보안 (Security)

| 항목 | 대응 |
|------|------|
| API 키 관리 | `.env` 파일로 분리, `.gitignore` 포함 |
| 입력 검증 | Pydantic 스키마 검증 |
| SQL Injection | SQLAlchemy ORM 사용 |
| XSS | React 기본 이스케이프 |
| CORS | 허용 오리진 명시 |

### 확장성 (Scalability)

| 영역 | 현재 | 확장 방안 |
|------|------|----------|
| 상품 수 | 1,000개 | 인덱스 최적화로 10만개 지원 |
| 검색 QPS | 10 | 캐싱, 레플리카 추가 |
| LLM 호출 | 동기 | 비동기 큐 도입 |

### 가용성 (Availability)

- 개발/데모 목적으로 단일 인스턴스 운영
- 프로덕션 시 컨테이너 오케스트레이션(K8s) 권장

---

## 6. 시스템 아키텍처 (System Architecture)

### 고수준 아키텍처

```mermaid
graph TB
    subgraph Frontend
        UI[React + TypeScript]
        UI --> API[API Client]
    end

    subgraph Backend
        FW[FastAPI]
        FW --> Search[Search Service]
        FW --> Chat[Chat Service]
        FW --> Events[Event Service]

        Search --> Embed[CLIP Embedding]
        Search --> VDB[(pgvector)]

        Chat --> Agent[LangChain Agent]
        Agent --> LLM[OpenAI/Claude]
        Agent --> Tools[Tool Functions]
        Tools --> Search
    end

    subgraph Database
        VDB --> PG[(PostgreSQL)]
        Events --> PG
    end

    API --> FW
```

### 컴포넌트별 설명

| 컴포넌트 | 역할 | 기술 |
|----------|------|------|
| Frontend | 사용자 인터페이스 | React 19, TypeScript, TailwindCSS |
| API Gateway | HTTP 요청 처리 | FastAPI, Pydantic |
| Search Service | 벡터 검색 로직 | CLIP, pgvector |
| Chat Service | AI 채팅 처리 | LangChain Agent |
| LLM | 자연어 생성 | GPT-4 / Claude |
| Database | 데이터 영속화 | PostgreSQL 17 + pgvector |

### 상세 아키텍처
> 📄 상세 다이어그램은 [docs/architecture.md](./architecture.md) 참조

---

## 7. 기술 스택 (Tech Stack)

### Frontend

| 기술 | 버전 | 선택 이유 |
|------|------|----------|
| React | 19.x | 컴포넌트 기반, 생태계 성숙 |
| TypeScript | 5.x | 타입 안전성, IDE 지원 |
| Vite | 7.x | 빠른 개발 서버, HMR |
| TailwindCSS | 4.x | 유틸리티 퍼스트, 빠른 스타일링 |
| Lucide React | latest | 일관된 아이콘 세트 |

### Backend

| 기술 | 버전 | 선택 이유 |
|------|------|----------|
| Python | 3.9+ | AI/ML 생태계, async 지원 |
| FastAPI | 0.100+ | 비동기, 자동 문서화, Pydantic 통합 |
| SQLAlchemy | 2.x | ORM, 쿼리 빌더 |
| Pydantic | 2.x | 데이터 검증, 스키마 정의 |
| Uvicorn | latest | ASGI 서버 |

### AI/ML

| 기술 | 모델/버전 | 선택 이유 |
|------|----------|----------|
| CLIP | openai/clip-vit-base-patch32 | 멀티모달 임베딩 표준 |
| LangChain | latest | 에이전트 프레임워크, Tool 패턴 |
| OpenAI | gpt-4-turbo-preview | 한국어 지원, Tool Calling |
| Anthropic | claude-3-haiku | 빠른 응답, 비용 효율 |

### Database

| 기술 | 버전 | 선택 이유 |
|------|------|----------|
| PostgreSQL | 17 | 안정성, 확장성 |
| pgvector | 0.8.1 | 네이티브 벡터 검색, HNSW 인덱스 |

### 인프라 (향후)

| 기술 | 용도 |
|------|------|
| Docker | 컨테이너화 |
| Docker Compose | 로컬 개발 환경 |
| GitHub Actions | CI/CD |

---

## 8. 팀 구성 및 역할 (Team & Roles)

> 본 프로젝트는 1인 개발이지만, 실제 팀 구성 시 아래와 같이 역할 분담 가능

| 역할 | 담당 업무 | 필요 스킬 |
|------|----------|----------|
| **PM** | 기획, 일정 관리, 이해관계자 소통 | 프로덕트 기획, 커뮤니케이션 |
| **Frontend** | React UI 개발, 사용자 경험 | React, TypeScript, TailwindCSS |
| **Backend** | API 개발, 비즈니스 로직 | Python, FastAPI, PostgreSQL |
| **ML Engineer** | 임베딩 생성, 검색 최적화, 에이전트 | CLIP, pgvector, LangChain |
| **DevOps** | 인프라, CI/CD, 모니터링 | Docker, GitHub Actions, K8s |

### 협업 도구

| 도구 | 용도 |
|------|------|
| GitHub | 코드 저장소, PR 리뷰 |
| GitHub Issues | 태스크 관리 |
| Slack/Discord | 실시간 커뮤니케이션 |
| Notion | 문서화 |

---

## 9. API 설계 (API Specification)

### 검색 API

#### POST `/api/search/text`
텍스트 쿼리로 상품 검색

**Request:**
```json
{
  "query": "검정 후디",
  "limit": 10,
  "category": "Topwear",
  "color": "Black",
  "brand": null,
  "session_id": "sess_abc123"
}
```

**Response:**
```json
{
  "products": [
    {
      "id": 1,
      "product_id": "10001",
      "name": "Black Hoodie",
      "category": "Topwear",
      "subcategory": "Sweatshirts",
      "color": "Black",
      "brand": "Brand A",
      "price": 45000,
      "description": "Comfortable cotton hoodie...",
      "image_path": "10001.jpg",
      "created_at": "2026-01-01T00:00:00Z",
      "similarity_score": 0.89
    }
  ],
  "total": 10,
  "query_embedding_time_ms": 45.2,
  "search_time_ms": 12.5
}
```
> `image_path`는 파일명(또는 상대 경로)이며, 실제 이미지는 `/images/{image_path}`로 접근합니다.

#### POST `/api/search/image`
이미지로 유사 상품 검색

**Request:** `multipart/form-data`
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| image | File | ✅ | 검색할 이미지 파일 |
| limit | int | ❌ | 결과 수 (기본 10) |
| category | string | ❌ | 카테고리 필터 |
| color | string | ❌ | 색상 필터 |
| session_id | string | ❌ | 세션 ID |

**Response:** 동일 (SearchResponse)

---

### 상품 API

#### GET `/api/products/{product_id}`
상품 상세 조회

**Response:**
```json
{
  "id": 1,
  "product_id": "10001",
  "name": "Black Hoodie",
  "category": "Topwear",
  "subcategory": "Sweatshirts",
  "color": "Black",
  "brand": "Brand A",
  "price": 45000,
  "description": "Comfortable cotton hoodie...",
  "image_path": "10001.jpg",
  "created_at": "2026-01-01T00:00:00Z"
}
```
> `image_path`는 파일명(또는 상대 경로)이며, 실제 이미지는 `/images/{image_path}`로 접근합니다.

#### GET `/api/products/{product_id}/similar`
유사 상품 조회

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| limit | int | 5 | 결과 수 |

---

### 채팅 API

#### POST `/api/chat/`
AI 어시스턴트 채팅

**Request:**
```json
{
  "message": "이 청바지에 어울리는 상의 추천해줘",
  "session_id": "sess_abc123",
  "history": [
    {"role": "user", "content": "청바지 검색해줘"},
    {"role": "assistant", "content": "청바지 검색 결과입니다..."}
  ]
}
```

**Response:**
```json
{
  "message": "청바지와 잘 어울리는 상의를 찾아봤습니다...",
  "tool_calls": [
    {"tool": "search_products_by_text", "args": {"query": "상의 티셔츠"}}
  ],
  "products": []
}
```

#### POST `/api/chat/summarize`
상품 요약 생성

**Request:**
```json
{
  "product_id": "10001",
  "language": "ko"
}
```

**Response:**
```json
{
  "product_id": "10001",
  "summary": "편안한 착용감의 블랙 면 후드티입니다...",
  "language": "ko"
}
```

#### POST `/api/chat/translate`
텍스트 번역

**Request:**
```json
{
  "text": "This is a comfortable hoodie",
  "target_language": "ko"
}
```

**Response:**
```json
{
  "original_text": "This is a comfortable hoodie",
  "translated_text": "이것은 편안한 후드티입니다",
  "target_language": "ko"
}
```

---

### 이벤트 API

#### POST `/api/events/`
사용자 이벤트 로깅

**Request:**
```json
{
  "session_id": "sess_abc123",
  "event_type": "click",
  "product_id": "10001",
  "meta": {
    "category": "Topwear",
    "color": "Black",
    "source": "search_result"
  }
}
```

**Event Types:**
| Type | Description |
|------|-------------|
| `click` | 상품 클릭 |
| `wishlist` | 찜하기 |
| `search` | 검색 수행 |
| `view` | 상품 조회 |

---

## 10. 데이터베이스 설계 (Database Schema)

### ERD

```mermaid
erDiagram
    products {
        int id PK
        varchar product_id UK
        varchar name
        varchar category
        varchar subcategory
        varchar color
        varchar brand
        decimal price
        text description
        varchar image_path
        vector embedding
        timestamp created_at
    }

    events {
        int id PK
        varchar session_id
        varchar event_type
        varchar product_id FK
        text meta
        timestamp created_at
    }

    products ||--o{ events : "tracked"
```

### 테이블 정의

#### products
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | SERIAL | PK | 내부 ID |
| product_id | VARCHAR(50) | UNIQUE, INDEX | 외부 상품 ID |
| name | VARCHAR(255) | NOT NULL | 상품명 |
| category | VARCHAR(100) | INDEX | 대분류 |
| subcategory | VARCHAR(100) | | 소분류 |
| color | VARCHAR(50) | INDEX | 색상 |
| brand | VARCHAR(100) | INDEX | 브랜드 |
| price | DECIMAL(10,2) | | 가격 |
| description | TEXT | | 상품 설명 |
| image_path | VARCHAR(500) | | 이미지 경로 |
| embedding | VECTOR(512) | | CLIP 임베딩 |
| created_at | TIMESTAMP | DEFAULT NOW() | 생성일시 |

#### events
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | SERIAL | PK | 내부 ID |
| session_id | VARCHAR(100) | INDEX | 세션 ID |
| event_type | VARCHAR(50) | INDEX | 이벤트 유형 |
| product_id | VARCHAR(50) | INDEX, FK | 상품 ID |
| meta | TEXT | | JSON 메타데이터 |
| created_at | TIMESTAMP | DEFAULT NOW() | 발생일시 |

### 인덱스 전략

```sql
-- 벡터 검색 인덱스 (HNSW)
CREATE INDEX idx_products_embedding ON products
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- 필터 인덱스
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_color ON products(color);
CREATE INDEX idx_products_brand ON products(brand);

-- 이벤트 분석 인덱스
CREATE INDEX idx_events_session ON events(session_id, created_at);
CREATE INDEX idx_events_type ON events(event_type, created_at);
```

---

## 11. 데이터 전략 (Data Strategy)

### 데이터 소스

| 소스 | URL | 라이선스 |
|------|-----|----------|
| Kaggle Fashion Product Images (Small) | [Link](https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small) | CC BY-NC-SA 4.0 |

### 데이터 규모

| 단계 | 상품 수 | 용도 |
|------|--------|------|
| 개발 | 100개 | 빠른 테스트 |
| 데모 | 1,000개 | 기본 데모 |
| 확장 | 5,000개 | 성능 테스트 |

### 데이터 파이프라인

```mermaid
flowchart LR
    A[Kaggle Dataset] --> B[download_data.py]
    B --> C[data/sample/]
    C --> D[seed_db.py]
    D --> E[(PostgreSQL)]
    C --> F[build_embeddings.py]
    F --> |CLIP| G[Vector Embeddings]
    G --> E
```

### 행동 로그 구조

| 필드 | 타입 | 설명 | 예시 |
|------|------|------|------|
| session_id | string | 세션 식별자 | "sess_abc123" |
| event_type | string | 이벤트 유형 | "click" |
| product_id | string | 상품 ID | "10001" |
| meta | JSON | 추가 정보 | {"source": "search"} |
| created_at | timestamp | 발생 시각 | "2026-01-18T10:00:00Z" |

### 라이선스 및 제약사항

- **비상업적 용도**: 데이터셋 라이선스에 따라 상업적 사용 불가
- **원본 명시**: 데모 시 원본 데이터셋 출처 표기 필수
- **이미지 저작권**: 실제 서비스 시 자체 이미지 필요

---

## 12. AI 설계 (AI Design)

### CLIP 임베딩 전략

```mermaid
flowchart TB
    subgraph Text Encoding
        T1[Text Query] --> T2[CLIP Text Encoder]
        T2 --> T3[512-dim Vector]
    end

    subgraph Image Encoding
        I1[Image File] --> I2[PIL Preprocessing]
        I2 --> I3[CLIP Image Encoder]
        I3 --> I4[512-dim Vector]
    end

    subgraph Vector Search
        T3 --> V1[Cosine Similarity]
        I4 --> V1
        DB[(Product Embeddings)] --> V1
        V1 --> R[Top-K Results]
    end
```

**임베딩 사양:**
| 항목 | 값 |
|------|-----|
| 모델 | openai/clip-vit-base-patch32 |
| 차원 | 512 |
| 정규화 | L2 Normalized |
| 유사도 | Cosine Similarity |

### 벡터 검색 (pgvector)

**HNSW 인덱스 설정:**
```sql
CREATE INDEX ON products
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);
```

| 파라미터 | 값 | 설명 |
|----------|-----|------|
| m | 16 | 그래프 연결 수 |
| ef_construction | 64 | 인덱스 빌드 정확도 |
| ef_search | 40 | 검색 시 탐색 범위 |

**검색 쿼리:**
```sql
SELECT *, 1 - (embedding <=> :query_vector) as similarity
FROM products
WHERE category = :category  -- Optional filter
ORDER BY embedding <=> :query_vector
LIMIT :limit;
```

### LangChain 에이전트 Tool 설계

```mermaid
flowchart TB
    U[User Message] --> A[LangChain Agent]
    A --> LLM[GPT-4 / Claude]
    LLM --> |Tool Call| T{Tool Selection}

    T --> T1[search_products_by_text]
    T --> T2[get_product_details]
    T --> T3[get_similar_products]
    T --> T4[summarize_product]
    T --> T5[get_styling_advice]

    T1 --> R[Tool Result]
    T2 --> R
    T3 --> R
    T4 --> R
    T5 --> R

    R --> LLM
    LLM --> |Final Answer| A
    A --> Response[Chat Response]
```

**Tool 목록:**

| Tool | 용도 | 입력 | 출력 |
|------|------|------|------|
| `search_products_by_text` | 텍스트 검색 | query, limit | 상품 목록 |
| `get_product_details` | 상품 상세 | product_id | 상품 정보 |
| `get_similar_products` | 유사 상품 | product_id, limit | 유사 상품 목록 |
| `summarize_product` | 상품 요약 | product_id, language | 요약 텍스트 |
| `get_styling_advice` | 스타일 조언 | product_id, question | 스타일 팁 |

**에이전트 시스템 프롬프트:**
```
You are a helpful fashion style assistant for a multimodal fashion search platform.

Your capabilities:
1. Search for products by text description
2. Get detailed product information
3. Find similar products for "complete the look" suggestions
4. Summarize products in Korean or English
5. Provide styling advice

Guidelines:
- Be friendly and helpful
- Give concise, practical fashion advice
- When recommending products, explain why they match the user's needs
- Always use the available tools to provide accurate information

Respond in the same language the user uses (Korean or English).
```

---

## 13. 리스크 및 대응책 (Risks & Mitigation)

| 리스크 | 영향도 | 발생 가능성 | 대응책 |
|--------|--------|------------|--------|
| **임베딩 생성 시간** | 높음 | 중간 | 상품 1,000개로 제한, 배치 처리 |
| **LLM API 비용** | 중간 | 높음 | Claude Haiku 사용, 토큰 제한 |
| **API 키 노출** | 높음 | 낮음 | .env 분리, .gitignore 적용 |
| **검색 품질 저하** | 중간 | 중간 | 하이브리드 검색(키워드+벡터), 리랭킹 |
| **LLM 환각** | 중간 | 중간 | Tool 기반 정보 조회, 프롬프트 개선 |
| **이미지 업로드 실패** | 낮음 | 낮음 | 파일 크기 제한, 에러 핸들링 |
| **DB 연결 실패** | 높음 | 낮음 | 연결 풀링, 재시도 로직 |

### 비상 대응 계획

| 상황 | 대응 |
|------|------|
| LLM API 장애 | Mock 응답 반환, 기본 검색으로 대체 |
| DB 장애 | 에러 페이지 표시, 관리자 알림 |
| 트래픽 급증 | 레이트 리밋 적용, 캐싱 강화 |

---

## 14. 향후 확장 계획 (Future Enhancements)

### Phase 2: 데이터 확장

| 기능 | 설명 | 우선순위 |
|------|------|----------|
| 네이버 쇼핑 API | 실제 상품 데이터 연동 | 높음 |
| 무신사 크롤링 | 트렌드 데이터 수집 (TOS 확인) | 중간 |
| 사용자 리뷰 | 리뷰 데이터 수집 및 분석 | 중간 |

### Phase 3: 기능 고도화

| 기능 | 설명 | 기술 |
|------|------|------|
| 실시간 이벤트 | 클릭스트림 실시간 처리 | Kafka, Redis Streams |
| 개인화 추천 | 협업 필터링 + 컨텐츠 기반 | Matrix Factorization |
| A/B 테스트 | 검색 알고리즘 비교 | Feature Flag |
| 음성 검색 | 음성 → 텍스트 변환 | Whisper |

### Phase 4: 인프라 강화

| 기능 | 설명 | 기술 |
|------|------|------|
| 컨테이너화 | 배포 자동화 | Docker, K8s |
| 모니터링 | 성능 추적, 알림 | Prometheus, Grafana |
| 로그 분석 | 검색/에러 분석 | ELK Stack |
| CDN | 이미지 캐싱 | CloudFront |

### 기술 부채 해소

| 항목 | 현재 | 개선 방향 |
|------|------|----------|
| 테스트 커버리지 | 낮음 | pytest 단위/통합 테스트 |
| 에러 핸들링 | 기본 | 구조화된 에러 응답 |
| 로깅 | 콘솔 | 구조화된 JSON 로깅 |
| 문서화 | 기본 | OpenAPI 자동 생성 활용 |

---

## 부록

### A. 용어 정의

| 용어 | 정의 |
|------|------|
| CLIP | Contrastive Language-Image Pre-training, OpenAI의 멀티모달 모델 |
| 임베딩 | 텍스트/이미지를 고차원 벡터로 변환한 것 |
| pgvector | PostgreSQL용 벡터 검색 확장 |
| HNSW | Hierarchical Navigable Small World, 근사 최근접 이웃 검색 알고리즘 |
| LangChain | LLM 애플리케이션 개발 프레임워크 |
| Tool Calling | LLM이 외부 함수를 호출하는 패턴 |

### B. 참고 자료

- [CLIP Paper](https://arxiv.org/abs/2103.00020)
- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [LangChain Documentation](https://python.langchain.com/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)

### C. 변경 이력

| 버전 | 날짜 | 변경 내용 | 작성자 |
|------|------|----------|--------|
| 1.0 | 2026-01-18 | 초기 작성 | Dev Team |
