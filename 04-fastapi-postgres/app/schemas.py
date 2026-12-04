from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["open", "done"]


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(
        default=None, min_length=1, max_length=200
    )
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[Status] = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    status: Status
    created_at: datetime
    updated_at: datetime
