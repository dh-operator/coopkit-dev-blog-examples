# 예제로 배우는 자동화·내부 도구 (블로그 글 4편의 예제 코드)

제안하는 저장소 이름: `coopkit-dev-blog-examples`.
라이선스는 MIT이고, 저작권 표기는 `Copyright (c) 2026 D. Kim`입니다
(`LICENSE` 파일).

네 편의 기술 블로그 글에 쓰인 예제 코드입니다. 각 폴더는 서로 독립적이며
고정(pinned)한 의존성과 테스트를 갖고 있습니다.

| 폴더 | 내용 | 테스트 |
|---|---|---|
| `01-playwright/` | 로컬 정적 페이지를 Playwright로 조작해 표를 CSV로 저장 | 실제 headless Chromium |
| `02-gmail-labels/` | Gmail 라벨 분류(규칙 → 라벨 ID → batchModify), 기본 dry-run | mock 서비스 + 샘플 JSON (실제 Gmail 호출 없음) |
| `03-llm-subtitle-qa/` | SRT 번역 규칙 검사(한국어 기본값). LLM 호출 코드는 없음 | 오프라인 |
| `04-fastapi-postgres/` | FastAPI + PostgreSQL 할 일 API | 실제 PostgreSQL (DATABASE_URL 필요) |

## 읽기 전에
- 실제로 실행한 것과 실행하지 못한 것은 `VERIFICATION.md`에 적었습니다.
  실행하지 못한 것: 실제 Gmail 호출, 실제 LLM 호출.
  `docker compose up -d`와 04 실DB 테스트는 실행해 `3 passed`를 확인했습니다.
- 비밀 정보(비밀번호, API 키, 토큰)는 코드에 넣지 않습니다.
  `.env.example`의 값은 자리표시용이며 실제로 쓰는 값이 아닙니다.
- 상표·로고 이미지는 포함하지 않았습니다.
- 라이선스는 MIT입니다. 저작권 표기는 `Copyright (c) 2026 D. Kim`입니다.

## 시작
각 폴더의 `README.md`대로 가상환경을 만들고 `pip install -r requirements.txt`
후 `python3 -m pytest -q`를 실행하세요.
