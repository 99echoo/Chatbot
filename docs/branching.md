# Git Branching Strategy (Minimal)

목표: **2명 이상이 동시에 작업**하더라도 충돌/중복을 최소화하면서, `main`은 항상 실행 가능한 상태를 유지합니다.

## 원칙 (최소 규칙)

1. `main`에는 직접 push 하지 않습니다. (항상 PR로만 합칩니다)
2. **작업 1개 = 브랜치 1개 = PR 1개**로 작게 쪼갭니다.
3. 브랜치는 오래 끌지 않습니다. (가능하면 1~2일 내 PR)
4. 머지 방식은 **Squash merge**(PR 1개 = `main` 커밋 1개)로 통일합니다.
5. 작업 중 충돌이 날 것 같으면 “먼저 PR로 작은 변경을 합친 뒤” 다음 작업을 이어갑니다.

## 브랜치 네이밍

- `feat/<scope>-<short>`: 기능 추가
- `fix/<scope>-<short>`: 버그 수정
- `docs/<short>`: 문서
- `chore/<short>`: 설정/정리

`<scope>` 예시:
- `web` (프론트: `apps/web`)
- `api` (백엔드: `apps/api`)
- `scripts` (데이터/임베딩 스크립트)
- `docs` (문서)

예시:
- `feat/web-search-filters`
- `fix/api-images-mount`
- `docs-branching-strategy`

## 기본 작업 흐름

1) `main` 최신화
```bash
git checkout main
git pull --rebase
```

2) 브랜치 생성
```bash
git checkout -b feat/web-search-filters
```

3) 작업 + 커밋(작게)
```bash
git add -A
git commit -m "feat(web): add search filters"
```

4) PR 오픈
- PR 설명에 “변경 범위(파일/모듈)”를 1~2줄로 적습니다.

5) 머지 직전 `main` 반영(충돌 예방)
```bash
git fetch origin
git rebase origin/main
```

6) PR을 Squash merge로 `main`에 합치기

## 충돌을 줄이는 분업 가이드 (현실 팁)

- 가능한 한 **서로 다른 디렉토리**를 맡습니다.
  - 예: A는 `apps/web/**`, B는 `apps/api/**`
- 공용 접점(자주 충돌나는 파일)은 “한 사람이 먼저 PR로 정리”합니다.
  - 예: API 계약/타입 변경이 필요하면
    1) `docs/*` + `apps/api/*`로 “계약 PR”을 먼저 합치고
    2) 그 다음 `apps/web/*` 적용 PR을 올립니다.
- 같은 파일을 동시에 건드려야 하면:
  - 먼저 작업 순서를 합의하고(누가 먼저 PR 올릴지)
  - 후속 작업자는 `main` 반영 후 수정합니다.

## `main`을 항상 실행 가능하게 유지하는 방법 (최소)

- 미완성 기능은 UI 노출을 막거나(숨김/비활성), 옵션/플래그로 묶어서 `main`에 들어가도 깨지지 않게 합니다.
- API 변경은 가능하면 “필드 추가/옵션화”로 하위호환을 유지합니다.

