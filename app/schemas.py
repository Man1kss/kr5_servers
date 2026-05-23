from pydantic import BaseModel, Field, field_validator
from typing import Optional
from enum import Enum

class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: int = Field(..., ge=1, le=5)

    @field_validator('title')
    def title_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Title cannot be empty')
        return v.strip()

class Task(TaskCreate):
    id: int
    owner_id: int

class TaskStatusUpdate(BaseModel):
    status: TaskStatus

class User(BaseModel):
    id: int
    role: str = "user"

class RoomUserMessage(BaseModel):
    type: str
    text: str