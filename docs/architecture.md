# Architecture Documentation

> **Version**: 1.0
> **Last Updated**: 2026-01-18

---

## 목차
1. [시스템 개요](#1-시스템-개요)
2. [프론트엔드 아키텍처](#2-프론트엔드-아키텍처)
3. [백엔드 아키텍처](#3-백엔드-아키텍처)
4. [AI/ML 파이프라인](#4-aiml-파이프라인)
5. [데이터 플로우](#5-데이터-플로우)
6. [배포 아키텍처](#6-배포-아키텍처)

---

## 1. 시스템 개요

### 전체 시스템 아키텍처

```mermaid
graph TB
    subgraph Client["👤 Client Layer"]
        Browser[Web Browser]
        Mobile[Mobile Browser]
    end

    subgraph Frontend["🎨 Frontend (React)"]
        UI[UI Components]
        State[State Management]
        API_Client[API Client]
    end

    subgraph Backend["⚙️ Backend (FastAPI)"]
        Gateway[API Gateway]

        subgraph Services["Services"]
            SearchSvc[Search Service]
            ChatSvc[Chat Service]
            EventSvc[Event Service]
            ProductSvc[Product Service]
        end

        subgraph AI["AI Layer"]
            EmbedSvc[Embedding Service]
            AgentSvc[Agent Service]
            LLMSvc[LLM Service]
        end
    end

    subgraph External["🌐 External APIs"]
        OpenAI[OpenAI API]
        Anthropic[Anthropic API]
    end

    subgraph Data["💾 Data Layer"]
        PG[(PostgreSQL)]
        Vector[(pgvector)]
        Files[/File Storage/]
    end

    Browser --> UI
    Mobile --> UI
    UI --> State
    State --> API_Client
    API_Client --> Gateway

    Gateway --> SearchSvc
    Gateway --> ChatSvc
    Gateway --> EventSvc
    Gateway --> ProductSvc

    SearchSvc --> EmbedSvc
    ChatSvc --> AgentSvc
    AgentSvc --> LLMSvc

    EmbedSvc --> Vector
    LLMSvc --> OpenAI
    LLMSvc --> Anthropic

    SearchSvc --> PG
    ProductSvc --> PG
    EventSvc --> PG
    EmbedSvc --> Files
```

### 계층별 책임

| 계층 | 책임 | 기술 |
|------|------|------|
| **Client** | 사용자 접점 | Web/Mobile Browser |
| **Frontend** | UI 렌더링, 상태 관리 | React, TypeScript |
| **API Gateway** | 요청 라우팅, 인증 | FastAPI |
| **Services** | 비즈니스 로직 | Python |
| **AI Layer** | ML 추론, LLM 호출 | CLIP, LangChain |
| **External APIs** | LLM 제공 | OpenAI, Anthropic |
| **Data** | 데이터 영속화 | PostgreSQL, pgvector |

---

## 2. 프론트엔드 아키텍처

### 컴포넌트 구조

```mermaid
graph TB
    subgraph App["App.tsx"]
        Header[Header]
        Main[Main Content]
        Modals[Modals]
    end

    subgraph Main
        SearchMode[Search Mode Toggle]
        Filters[Filters (Category/Color/Brand)]
        SearchInput[Search Input]
        Results[Results Grid]
    end

    subgraph SearchInput
        SearchBar[SearchBar.tsx]
        ImageUpload[ImageUpload.tsx]
    end

    subgraph Results
        ProductGrid[ProductGrid.tsx]
        ProductCard[ProductCard.tsx]
    end

    subgraph Modals
        ProductModal[ProductModal.tsx]
        ChatPanel[ChatPanel.tsx]
    end

    SearchMode --> SearchBar
    SearchMode --> ImageUpload
    Filters --> SearchInput
    ProductGrid --> ProductCard
```

### 컴포넌트 명세

| 컴포넌트 | 파일 | 책임 |
|----------|------|------|
| `App` | `App.tsx` | 메인 레이아웃, 전역 상태 |
| `Filters` | `App.tsx` | 카테고리/색상/브랜드 필터 선택 |
| `SearchBar` | `SearchBar.tsx` | 텍스트 검색 입력 |
| `ImageUpload` | `ImageUpload.tsx` | 이미지 업로드 UI |
| `ProductGrid` | `ProductGrid.tsx` | 상품 목록 그리드 |
| `ProductCard` | `ProductCard.tsx` | 개별 상품 카드 |
| `ProductModal` | `ProductModal.tsx` | 상품 상세 모달 |
| `ChatPanel` | `ChatPanel.tsx` | AI 채팅 패널 |

### 상태 관리

```mermaid
stateDiagram-v2
    [*] --> Idle

    state Idle {
        [*] --> TextMode
        TextMode --> ImageMode: Toggle
        ImageMode --> TextMode: Toggle
    }

    Idle --> Searching: Submit Query
    Searching --> Results: API Response
    Results --> ProductDetail: Click Product
    ProductDetail --> Results: Close Modal

    state ChatFlow {
        ChatClosed --> ChatOpen: Open Panel
        ChatOpen --> Thinking: Send Message
        Thinking --> ChatOpen: Response
        ChatOpen --> ChatClosed: Close Panel
    }
```

### 훅 (Hooks)

```typescript
// useSession.ts - 세션 관리
const { sessionId } = useSession();

// API 호출 함수
const response = await searchByText(query, { session_id: sessionId, category, color, brand });
const response = await searchByImage(file, { session_id: sessionId, category, color, brand });
const product = await getProduct(productId);
const similar = await getSimilarProducts(productId, limit);
```

---

## 3. 백엔드 아키텍처

### 디렉토리 구조

```
apps/api/
├── main.py                 # 애플리케이션 진입점
├── requirements.txt        # 의존성
├── .env.example           # 환경변수 템플릿
└── app/
    ├── config.py          # 설정 관리
    ├── models/            # SQLAlchemy 모델
    │   ├── database.py    # DB 연결
    │   └── product.py     # Product, Event 모델
    ├── schemas/           # Pydantic 스키마
    │   ├── product.py     # 검색 요청/응답
    │   ├── event.py       # 이벤트 스키마
    │   └── chat.py        # 채팅 스키마
    ├── routers/           # API 엔드포인트
    │   ├── search.py      # /api/search/*
    │   ├── products.py    # /api/products/*
    │   ├── events.py      # /api/events/*
    │   └── chat.py        # /api/chat/*
    └── services/          # 비즈니스 로직
        ├── embedding.py   # CLIP 임베딩
        ├── search.py      # 벡터 검색
        ├── llm.py         # LLM 호출
        └── agent.py       # LangChain 에이전트
```

### 요청 흐름

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Router
    participant S as Service
    participant E as Embedding
    participant DB as PostgreSQL

    C->>R: POST /api/search/text
    R->>S: search_by_text(query)
    S->>E: get_text_embedding(query)
    E-->>S: vector[512]
    S->>DB: SELECT ... ORDER BY embedding <=> vector
    DB-->>S: products[]
    S-->>R: SearchResponse
    R-->>C: JSON Response
```

### 서비스 계층

```mermaid
classDiagram
    class SearchService {
        +db: Session
        +embedding_service: EmbeddingService
        +search_by_text(query, limit, filters)
        +search_by_image(image_bytes, limit, filters)
        +get_similar_products(product_id, limit)
    }

    class EmbeddingService {
        +model: CLIPModel
        +processor: CLIPProcessor
        +get_text_embedding(text)
        +get_image_embedding(image_bytes)
    }

    class LLMService {
        +provider: str
        +summarize(text, language)
        +translate(text, target_language)
        +generate_style_advice(product, question)
    }

    class StyleAssistantAgent {
        +db: Session
        +tools: List[Tool]
        +executor: AgentExecutor
        +chat(message, history)
    }

    SearchService --> EmbeddingService
    StyleAssistantAgent --> SearchService
    StyleAssistantAgent --> LLMService
```

### API 라우터 구성

| 라우터 | 경로 | 핸들러 |
|--------|------|--------|
| `search.py` | `/api/search/text` | `search_by_text()` |
| `search.py` | `/api/search/image` | `search_by_image()` |
| `products.py` | `/api/products/{id}` | `get_product()` |
| `products.py` | `/api/products/{id}/similar` | `get_similar()` |
| `events.py` | `/api/events/` | `log_event()` |
| `chat.py` | `/api/chat/` | `chat()` |
| `chat.py` | `/api/chat/summarize` | `summarize_product()` |
| `chat.py` | `/api/chat/translate` | `translate_text()` |

---

## 4. AI/ML 파이프라인

### CLIP 임베딩 파이프라인

```mermaid
flowchart LR
    subgraph Input
        T[Text Query]
        I[Image File]
    end

    subgraph Preprocessing
        TP[Tokenization]
        IP[Image Transform<br/>224x224, Normalize]
    end

    subgraph CLIP["CLIP Model"]
        TE[Text Encoder<br/>Transformer]
        IE[Image Encoder<br/>ViT-B/32]
    end

    subgraph Output
        TV[Text Vector<br/>512-dim]
        IV[Image Vector<br/>512-dim]
        NV[Normalized Vector]
    end

    T --> TP --> TE --> TV --> NV
    I --> IP --> IE --> IV --> NV
```

### 벡터 검색 알고리즘

```mermaid
flowchart TB
    subgraph Query
        Q[Query Vector]
    end

    subgraph HNSW["HNSW Index"]
        L0[Layer 0<br/>Entry Point]
        L1[Layer 1]
        L2[Layer 2<br/>All Nodes]
    end

    subgraph Search
        N1[Nearest Neighbor Search]
        N2[Beam Search]
        N3[Candidate Filtering]
    end

    subgraph Result
        R[Top-K Results]
    end

    Q --> L0
    L0 --> L1
    L1 --> L2
    L2 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> R
```

### LangChain 에이전트 흐름

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent
    participant LLM as GPT-4/Claude
    participant T as Tools

    U->>A: "검정 후디 추천해줘"
    A->>LLM: System Prompt + User Message

    loop Tool Calling
        LLM->>A: Tool Call: search_products_by_text
        A->>T: execute("검정 후디", limit=5)
        T-->>A: Products JSON
        A->>LLM: Tool Result
    end

    LLM-->>A: Final Response
    A-->>U: "검정 후디 5개를 찾았습니다..."
```

### Tool 상세

```mermaid
graph LR
    subgraph Tools
        T1[search_products_by_text<br/>텍스트 검색]
        T2[get_product_details<br/>상품 상세]
        T3[get_similar_products<br/>유사 상품]
        T4[summarize_product<br/>상품 요약]
        T5[get_styling_advice<br/>스타일 조언]
    end

    subgraph Backend
        SS[Search Service]
        PS[Product Query]
        LS[LLM Service]
    end

    T1 --> SS
    T2 --> PS
    T3 --> SS
    T4 --> LS
    T5 --> LS
```

---

## 5. 데이터 플로우

### 검색 데이터 플로우

```mermaid
flowchart TB
    subgraph User["사용자 입력"]
        TQ[텍스트 쿼리<br/>"검정 후디"]
        IQ[이미지 업로드<br/>hoodie.jpg]
    end

    subgraph Embedding["임베딩 생성"]
        TE[CLIP Text Encoder]
        IE[CLIP Image Encoder]
        V[512차원 벡터]
    end

    subgraph Search["벡터 검색"]
        HNSW[HNSW Index]
        COS[코사인 유사도]
        FILTER[필터 적용<br/>category, color, brand]
    end

    subgraph Result["결과"]
        RANK[유사도 정렬]
        TOP[Top-K 선택]
        RES[검색 결과]
    end

    TQ --> TE --> V
    IQ --> IE --> V
    V --> HNSW --> COS --> FILTER --> RANK --> TOP --> RES
```

### 이벤트 데이터 플로우

```mermaid
flowchart LR
    subgraph Actions["사용자 행동"]
        S[검색]
        C[클릭]
        W[찜하기]
        V[조회]
    end

    subgraph Frontend
        EL[Event Logger]
        API[API Client]
    end

    subgraph Backend
        ER[Event Router]
        ES[Event Service]
    end

    subgraph Storage
        DB[(events 테이블)]
    end

    subgraph Analytics["분석 (향후)"]
        PA[패턴 분석]
        PE[개인화]
    end

    S --> EL
    C --> EL
    W --> EL
    V --> EL
    EL --> API --> ER --> ES --> DB
    DB -.-> PA
    PA -.-> PE
```

### 채팅 데이터 플로우

```mermaid
flowchart TB
    subgraph Input
        UM[User Message]
        HIS[Chat History]
    end

    subgraph Agent["LangChain Agent"]
        SYS[System Prompt]
        LLM[LLM API]
        TC[Tool Calling]
    end

    subgraph Tools
        T1[search_products_by_text]
        T2[get_product_details]
        T3[get_similar_products]
        T4[summarize_product]
        T5[get_styling_advice]
    end

    subgraph Services
        SS[Search Service]
        LS[LLM Service]
        DB[(PostgreSQL)]
    end

    subgraph Output
        AM[Assistant Message]
        PR[Related Products]
    end

    UM --> SYS
    HIS --> SYS
    SYS --> LLM
    LLM --> TC

    TC --> T1 --> SS --> DB
    TC --> T2 --> DB
    TC --> T3 --> SS --> DB
    TC --> T4 --> LS
    TC --> T5 --> LS

    LLM --> AM
    T1 --> PR
    T3 --> PR
```

---

## 6. 배포 아키텍처

### 현재 (로컬 개발)

```mermaid
graph TB
    subgraph Local["로컬 머신"]
        subgraph Frontend
            Vite[Vite Dev Server<br/>:5173]
        end

        subgraph Backend
            Uvicorn[Uvicorn<br/>:8000]
        end

        subgraph Database
            PG[PostgreSQL 17<br/>:5432]
        end

        subgraph Storage
            Files[/data/sample/images/]
        end
    end

    Browser[Browser] --> Vite
    Vite --> Uvicorn
    Uvicorn --> PG
    Uvicorn --> Files
```
> 로컬 개발에서는 `data/sample/images/`의 상품 이미지를 FastAPI가 `/images/{image_path}`로 서빙합니다.

### 향후 (Docker Compose)

```mermaid
graph TB
    subgraph Docker["Docker Network"]
        subgraph Services
            FE[frontend<br/>nginx:80]
            BE[backend<br/>uvicorn:8000]
        end

        subgraph Data
            DB[postgres:5432<br/>+ pgvector]
            VOL[/data volume]
        end
    end

    Client[Client] --> FE
    FE --> BE
    BE --> DB
    BE --> VOL
```

### 프로덕션 (예시)

```mermaid
graph TB
    subgraph Internet
        Users[Users]
    end

    subgraph CDN
        CF[CloudFront]
    end

    subgraph AWS["AWS VPC"]
        subgraph Public
            ALB[Application<br/>Load Balancer]
        end

        subgraph Private
            subgraph ECS["ECS Cluster"]
                FE1[Frontend x2]
                BE1[Backend x2]
            end

            subgraph RDS
                PG[RDS PostgreSQL<br/>+ pgvector]
            end

            subgraph Storage
                S3[S3 Bucket<br/>Images]
            end
        end
    end

    Users --> CF
    CF --> ALB
    ALB --> FE1
    FE1 --> BE1
    BE1 --> PG
    BE1 --> S3
```

---

## 부록

### A. 포트 구성

| 서비스 | 포트 | 프로토콜 |
|--------|------|----------|
| Frontend (Vite) | 5173 | HTTP |
| Backend (FastAPI) | 8000 | HTTP |
| PostgreSQL | 5432 | TCP |

### B. 환경변수

```bash
# Database
DATABASE_URL=postgresql://localhost/fashion_ai

# LLM
LLM_PROVIDER=openai  # or anthropic
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# ML
CLIP_MODEL=openai/clip-vit-base-patch32
```

### C. 외부 의존성

| 서비스 | 용도 | 비용 모델 |
|--------|------|----------|
| OpenAI API | GPT-4 LLM | 토큰당 과금 |
| Anthropic API | Claude LLM | 토큰당 과금 |
| Hugging Face | CLIP 모델 | 무료 |
