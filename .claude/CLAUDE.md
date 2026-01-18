# Multimodal Fashion AI - 프로젝트 가이드

## 프로젝트 개요
- **프로젝트명**: Musinsa-like 멀티모달 상품 검색 + 스타일 어시스턴트 데모
- **목표**: 3일 안에 무신사 AI Native Engineer JD에 맞춘 데모 구현
- **핵심 기능**: 이미지/텍스트 멀티모달 검색, AI 스타일 어시스턴트, 다국어 요약, 세션 개인화

---

## 기술 스택

| 영역 | 기술 |
|------|------|
| Frontend | React 19 + TypeScript + Vite + TailwindCSS |
| Backend | Python 3.9 + FastAPI + Pydantic |
| Database | PostgreSQL 17 + pgvector 0.8.1 |
| AI/ML | CLIP (openai/clip-vit-base-patch32) |
| LLM | OpenAI GPT-4 / Anthropic Claude (선택) |
| Agent | LangChain (Tool 호출 방식) |

---

## 프로젝트 구조

```
/Users/dh/Desktop/Chatbot/
├── apps/
│   ├── api/                    # FastAPI Backend
│   │   ├── main.py             # 진입점
│   │   ├── requirements.txt
│   │   ├── .env.example
│   │   └── app/
│   │       ├── config.py       # 설정
│   │       ├── models/         # SQLAlchemy 모델
│   │       ├── schemas/        # Pydantic 스키마
│   │       ├── routers/        # API 엔드포인트
│   │       └── services/       # 비즈니스 로직
│   └── web/                    # React Frontend
│       ├── src/
│       │   ├── App.tsx
│       │   ├── components/     # UI 컴포넌트
│       │   ├── hooks/          # 커스텀 훅
│       │   └── utils/          # API 클라이언트
│       ├── package.json
│       └── vite.config.ts
├── scripts/
│   ├── download_data.py        # Kaggle 데이터 다운로드
│   ├── seed_db.py              # DB 시딩
│   └── build_embeddings.py     # CLIP 임베딩 생성
├── data/
│   └── sample/                 # 샘플 데이터 (products.csv + images/)
└── README.md
```

---

## 실행 방법

### 1. 환경 설정 (완료됨)
```bash
# PostgreSQL 17 + pgvector 설치됨
# 데이터베이스: fashion_ai (vector 확장 활성화)
export PATH="/opt/homebrew/opt/postgresql@17/bin:$PATH"
```

### 2. 백엔드 실행
```bash
cd apps/api
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # API 키 입력
python main.py
# → http://localhost:8000
```

### 3. 프론트엔드 실행
```bash
cd apps/web
npm install
npm run dev
# → http://localhost:5173
```

### 4. 데이터 준비
```bash
# 1. Kaggle 데이터 다운로드 (1000개 샘플)
python scripts/download_data.py --sample 1000

# 2. DB 테이블 생성 + 시딩
python scripts/seed_db.py

# 3. CLIP 임베딩 생성
python scripts/build_embeddings.py
```

---

## 브랜치 전략 (Minimal)

- `docs/branching.md` 참고

---

## API 엔드포인트

| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/search/text` | 텍스트로 상품 검색 |
| POST | `/api/search/image` | 이미지로 유사 상품 검색 |
| GET | `/api/products/{id}` | 상품 상세 |
| GET | `/api/products/{id}/similar` | 유사 상품 목록 |
| POST | `/api/events/` | 이벤트 로깅 (click/wishlist/search/view) |
| POST | `/api/chat/` | AI 어시스턴트 채팅 |
| POST | `/api/chat/summarize` | 상품 요약 (ko/en) |
| POST | `/api/chat/translate` | 텍스트 번역 |

---

## 환경 변수 (.env)

```bash
DATABASE_URL=postgresql://localhost/fashion_ai
LLM_PROVIDER=openai  # or anthropic
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
CLIP_MODEL=openai/clip-vit-base-patch32
```

---

## 구현 상태

### ✅ Day 1 완료
- [x] PostgreSQL 17 + pgvector 설치
- [x] 프로젝트 구조 생성
- [x] FastAPI 백엔드 (모델, 스키마, 라우터, 서비스)
- [x] React 프론트엔드 (검색, 결과, 상세, 채팅)
- [x] 데이터 다운로드/시딩/임베딩 스크립트
- [x] README.md, .gitignore, .env.example

### 🔄 Day 2 진행 예정
- [ ] 데이터 다운로드 및 임베딩 생성 실행
- [ ] 전체 통합 테스트
- [ ] 에러 핸들링 개선
- [ ] 검색 품질 튜닝

### 📋 Day 3 예정
- [ ] pytest 테스트 추가
- [ ] Docker Compose 구성
- [ ] 데모 시나리오 문서화
- [ ] 성능 측정 (p95 응답시간)

---

## 데이터 전략

- **소스**: Kaggle Fashion Product Images (Small)
- **샘플 크기**: 1,000개 (확장 시 5,000개)
- **라이선스**: 데모/교육 목적, 원본 링크 명시
- **행동 로그**: 세션 기반 가상 이벤트 생성

---

## 코드 컨벤션

- **Python**: Black + isort + flake8
- **TypeScript**: ESLint + Prettier
- **커밋**: Conventional Commits (feat/fix/docs/refactor)

---

## 참고 링크

- [Kaggle Dataset](https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small)
- [CLIP Model](https://huggingface.co/openai/clip-vit-base-patch32)
- [pgvector](https://github.com/pgvector/pgvector)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
