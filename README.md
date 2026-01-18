# Multimodal Fashion AI

멀티모달 상품 검색 + AI 스타일 어시스턴트 데모 프로젝트

## Features

- **멀티모달 검색**: 텍스트 또는 이미지로 유사한 패션 상품 검색
- **AI 스타일 어시스턴트**: 코디 추천, 상품 설명, 다국어 요약
- **개인화**: 세션 기반 행동 로그로 검색 결과 개인화

## Tech Stack

### Frontend
- React 18 + TypeScript
- Vite
- TailwindCSS
- Lucide Icons

### Backend
- Python 3.9 + FastAPI
- CLIP (openai/clip-vit-base-patch32)
- LangChain + OpenAI/Anthropic

### Database
- PostgreSQL + pgvector

## Quick Start

### 1. Prerequisites

```bash
# Install PostgreSQL with pgvector (macOS)
brew install postgresql@17 pgvector
brew services start postgresql@17

# Add to PATH
export PATH="/opt/homebrew/opt/postgresql@17/bin:$PATH"

# Create database
createdb fashion_ai
psql -d fashion_ai -c "CREATE EXTENSION vector;"
```

### 2. Setup Kaggle API

```bash
# 1. Go to https://www.kaggle.com/settings
# 2. Click "Create New Token" under API
# 3. Save kaggle.json to ~/.kaggle/
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

### 3. Backend Setup

```bash
cd apps/api

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your API keys

# Run server
python main.py
```

### 4. Frontend Setup

```bash
cd apps/web

# Install dependencies
npm install

# Run dev server
npm run dev
```

### 5. Data Preparation

```bash
# Download and prepare sample data (1000 products)
python scripts/download_data.py --sample 1000

# Initialize database and seed products
python scripts/seed_db.py

# Generate CLIP embeddings
python scripts/build_embeddings.py
```

## Project Structure

```
.
├── apps/
│   ├── api/                 # FastAPI Backend
│   │   ├── app/
│   │   │   ├── models/      # SQLAlchemy models
│   │   │   ├── routers/     # API endpoints
│   │   │   ├── schemas/     # Pydantic schemas
│   │   │   └── services/    # Business logic
│   │   ├── main.py
│   │   └── requirements.txt
│   └── web/                 # React Frontend
│       ├── src/
│       │   ├── components/  # UI components
│       │   ├── hooks/       # Custom hooks
│       │   └── utils/       # API client, utilities
│       └── package.json
├── scripts/
│   ├── download_data.py     # Kaggle data downloader
│   ├── seed_db.py           # Database seeding
│   └── build_embeddings.py  # CLIP embedding generator
├── data/
│   └── sample/              # Sample dataset
└── docs/
    └── branching.md          # Git 브랜치 전략(최소)
```

## Development Workflow

- Branching strategy: `docs/branching.md`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/search/text` | 텍스트로 상품 검색 |
| POST | `/api/search/image` | 이미지로 유사 상품 검색 |
| GET | `/api/products/{id}` | 상품 상세 정보 |
| GET | `/api/products/{id}/similar` | 유사 상품 목록 |
| POST | `/api/events/` | 사용자 이벤트 로깅 |
| POST | `/api/chat/` | AI 어시스턴트 채팅 |
| POST | `/api/chat/summarize` | 상품 요약 (한국어/영어) |
| POST | `/api/chat/translate` | 텍스트 번역 |

## Demo Scenarios

### 1. 텍스트 검색
```
검색: "검정 크롭 후디 미니멀"
→ 검정 후디 계열 상품 Top 10
```

### 2. 이미지 검색
```
이미지 업로드 → 유사한 스타일의 상품 Top 10
```

### 3. AI 스타일 어시스턴트
```
"이 후디랑 어울리는 바지 추천해줘"
→ 검색 + 코디 추천 응답
```

## Data Source

- [Kaggle Fashion Product Images (Small)](https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small)
- License: Demo/Educational purposes

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| DATABASE_URL | PostgreSQL connection string | Yes |
| OPENAI_API_KEY | OpenAI API key | For chat features |
| ANTHROPIC_API_KEY | Anthropic API key | Alternative to OpenAI |
| LLM_PROVIDER | "openai" or "anthropic" | Default: openai |

## License

MIT
