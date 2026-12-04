# 04 - FastAPI + PostgreSQL 작은 내부 도구 (할 일 API)

FastAPI + SQLAlchemy로 만든 아주 작은 할 일(Task) CRUD API입니다.
공개 서비스용이 아니라 **내 컴퓨터에서만 쓰는 기록용 API**를 가정합니다.
인증이 없으므로 인터넷에 열지 마세요.

## 실행해 본 것 / 못 해 본 것
- `docker compose up -d`로 `postgres:17-alpine`(PostgreSQL 17.12)을
  `127.0.0.1:54329`에 띄운 뒤, 테스트 3개를 붙여 `3 passed`를 확인했습니다.
  자세한 기록은 `../VERIFICATION.md`.
- `DATABASE_URL`이 없으면 DB 테스트는 `skipped`로 표시되며 통과가 아닙니다.

## 설치와 실행 (Python 3.11+)
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # 열어서 비밀번호를 바꾸세요(두 곳 모두)
docker compose up -d             # 127.0.0.1:54329에만 열립니다
set -a; source .env; set +a      # .env의 값을 환경 변수로(Windows는 직접 설정)
python3 -m pytest -q
```

## 서버 실행 (내 컴퓨터에서만)
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8008
```
`--host 0.0.0.0`은 같은 네트워크의 다른 기기에도 열리므로 쓰지 마세요.

## 주의
- 테스트는 `docker compose down -v`를 하지 않으며, 테스트가 만든 행만
  지웁니다. 그래도 **실제 할 일을 넣어 둔 DB에서는 돌리지 마세요**.
  `DATABASE_URL`을 별도 DB(예: `.../app_test`)로 지정하는 편이 안전합니다.
- 테이블은 앱 시작 때 `create_all`로 만듭니다. 예제용이며, 컬럼을 바꿔야
  하면 Alembic 같은 마이그레이션 도구가 필요합니다.
- 상태(`status`)는 `open`, `done`만 받고, 제목은 1~200자입니다.

## 구성
- `app/`: FastAPI 앱, SQLAlchemy 모델, Pydantic 스키마, DB 세션
- `docker-compose.yml`: PostgreSQL 17 (127.0.0.1:54329)
- `.env.example`: 자리표시용 값(실제 비밀번호 아님)
- `tests/test_api.py`: 실DB 대상 테스트
