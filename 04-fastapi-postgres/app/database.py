import os
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# 기본값에 비밀번호를 두지 않는다. 없으면 바로 KeyError로 멈춘다.
DATABASE_URL = os.environ["DATABASE_URL"]

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(
    bind=engine, autoflush=False, expire_on_commit=False
)


def get_db() -> Iterator[Session]:
    """요청마다 세션 하나. commit은 엔드포인트가 직접 한다.

    yield 뒤의 코드는 응답을 보낸 뒤 실행되므로, 여기서 commit하면
    실패해도 클라이언트는 이미 성공(200)을 받는다.
    """
    with SessionLocal() as session:
        yield session
