# VERIFICATION (v2)

2026-12-03 (Asia/Seoul)에 이 폴더의 코드를 실제로 실행한 기록입니다.
이전 버전(`example-repo/`)의 `VERIFICATION.md`와 다른 환경에서 다시 측정했습니다.

## 환경
- Python 3.13.5, Linux x86_64. 예제마다 새 가상환경에 각 `requirements.txt`를
  그대로 설치해 실행했습니다.
- Playwright 1.65.3 / Chromium 159.0.8154.6 (headless)
- Docker 26.1.5+dfsg1, Docker Compose 2.26.1-4. 이 환경은 systemd로 docker
  서비스를 시작하지 못해, dockerd를 수동으로 띄운 뒤 사용했습니다.
- 04 최종 확인은 `docker compose up -d`의 `postgres:17-alpine`
  (PostgreSQL 17.12, 127.0.0.1:54329, 빈 데이터베이스 `app`)에 붙여 실행했습니다.

## 결과
| 예제 | 명령 | 결과 | 비고 |
|---|---|---|---|
| 01-playwright | `python3 -m pytest -q` | **2 passed** | 실제 headless Chromium. `-W error::DeprecationWarning` |
| 02-gmail-labels | `python3 -m pytest -q` | **10 passed** | mock 서비스와 샘플 JSON. **실제 Gmail 호출 없음** |
| 03-llm-subtitle-qa | `python3 -m pytest -q` | **6 passed** | 오프라인. **LLM 호출 코드 없음** |
| 04-fastapi-postgres | `docker compose up -d` 후 `DATABASE_URL=... python3 -m pytest -q` | **3 passed** | compose의 PostgreSQL 17.12(alpine), 빈 DB에서 시작 |
| 04-fastapi-postgres | `DATABASE_URL` 없이 | **3 skipped** | 실DB 테스트는 건너뜀(통과 아님) |

추가로 확인한 것:
- 04: `docker compose up -d`로 컨테이너가 healthy가 된 뒤 테스트 3 passed.
  compose 포트는 `127.0.0.1:54329`만 열려 있음을 `docker compose ps`로 확인.
- 04: `uvicorn app.main:app --host 127.0.0.1`로 띄워 `POST /tasks`는 201,
  `PATCH`에 `status: "banana"`는 422. 소켓은 `127.0.0.1`에만 열림.
- 04: 테스트 종료 후 `tasks` 테이블의 행 수는 0(테스트가 만든 행을 지움).
- 04: `.env` 파일에서 `set -a; source .env; set +a`로 환경 변수를 읽는 흐름으로도 3 passed.
- 02: `python3 cli.py --fixture fixtures/sample_messages.json`은 NOTICE/BILLING/NEWSLETTER 각 1건 출력.
- 03: `python3 -m subtitle_qa.qa_cli --src ... --tgt ...` 실행됨.
- `ruff check --select F,B`: 지적 없음. `pip-audit`(설치된 의존성 전체): 앱 의존성 취약점 없음
  (가상환경에 딸린 pip 자체만 지적됨).

## 실행하지 못한 것
- 실제 Gmail 계정 호출(`auth.py`의 브라우저 동의, `cli.py --live`, `--apply`)
- 실제 LLM 호출 (이 레포에는 호출 코드가 없음)
- Playwright의 다운로드(`expect_download`)와 `storage_state` (예제에 없음)
- 한국어 Google Cloud 콘솔 화면의 메뉴 이름 (영문 공식 퀵스타트 기준으로만 적음)

## 이전 버전(example-repo)에서 고친 것 (재현으로 확인)
- 01: 선택자에 `O'Brien`을 넣으면 `Unexpected token "Brien"` 오류. → `get_by_role`/`expect`로 교체.
  고정 포트 8765와 `os.chdir()` 제거.
- 02: `"notice" in subject`가 먼저라 "Invoice notice"가 NOTICE로, `"news@" in from`이라
  `breaking.news@x.com`이 NEWSLETTER로 분류됨. 조회·라벨 ID 매핑·적용 코드 없음.
- 03: 기본값이 영어 기준(42자, 17 CPS)이라 한국어 자막에 맞지 않음. BOM이 있는 SRT에서 첫 큐가
  사라짐(`[2]`만 파싱). 항상 참인 단언(`or isinstance(...)`).
- 04: `TestClient(app)`를 `with` 없이 써서 빈 DB에서 `relation "tasks" does not exist`로 실패.
  commit을 `yield` 뒤에서 하면 commit이 실패해도 201이 나가고 데이터는 저장되지 않음(FastAPI 0.165.0).
  compose가 `0.0.0.0`으로 포트를 열고, README는 `uvicorn --host 0.0.0.0`을 안내.
- 저장소: `.gitignore`의 `.env.*`가 `.env.example`까지 무시하던 것을 `!.env.example`로 수정.
  옛 초안 폴더 `blog-posts/`, `__pycache__`, `.pytest_cache` 제외.

## 라이선스와 저장소 이름
- 라이선스: MIT, Copyright (c) 2026 D. Kim (`LICENSE`). 제안 저장소 이름: `coopkit-dev-blog-examples`.
- 저장소 공개 URL은 아직 없음(게시 승인 후 기입).
