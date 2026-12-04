from contextlib import asynccontextmanager
from typing import Annotated, List

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import engine, get_db
from .models import Base, Task
from .schemas import TaskCreate, TaskOut, TaskUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 예제용. 컬럼을 바꿔야 하면 Alembic 같은 마이그레이션 도구를 쓴다.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Task Tracker", lifespan=lifespan)
DB = Annotated[Session, Depends(get_db)]


def get_or_404(db: Session, task_id: int) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Not found")
    return task


@app.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, db: DB):
    task = Task(
        title=payload.title,
        description=payload.description,
        status="open",
    )
    db.add(task)
    db.commit()  # 실패하면 예외 -> 500. 응답 뒤에 실패하지 않는다.
    return task


@app.get("/tasks", response_model=List[TaskOut])
def list_tasks(db: DB):
    return db.scalars(select(Task).order_by(Task.id)).all()


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: DB):
    return get_or_404(db, task_id)


@app.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, db: DB):
    task = get_or_404(db, task_id)
    changes = payload.model_dump(
        exclude_unset=True, exclude_none=True
    )
    for field, value in changes.items():
        setattr(task, field, value)
    db.commit()
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: DB):
    task = get_or_404(db, task_id)
    db.delete(task)
    db.commit()
