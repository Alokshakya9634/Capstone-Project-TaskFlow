from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List

# User Schemas
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

    @field_validator("name", "password")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Field cannot be empty or whitespace only")
        return v.strip()

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True

# Project Schemas
class ProjectCreate(BaseModel):
    title: str
    owner_id: int

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Project title cannot be empty")
        return v.strip()

class ProjectResponse(BaseModel):
    id: int
    title: str
    owner_id: int

    class Config:
        from_attributes = True

# Task Schemas
class TaskCreate(BaseModel):
    title: str
    priority: str = Field(..., description="Priority must be low, medium, or high")
    due_date: Optional[str] = None
    status: Optional[str] = "todo"
    project_id: int

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str) -> str:
        stripped = v.strip() if v else ""
        if not stripped:
            raise ValueError("Task title cannot be blank or whitespace only")
        return stripped

    @field_validator("priority")
    @classmethod
    def priority_must_be_valid(cls, v: str) -> str:
        v_lower = v.lower().strip()
        if v_lower not in {"low", "medium", "high"}:
            raise ValueError("Priority must be one of: 'low', 'medium', 'high'")
        return v_lower

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[str] = None
    status: Optional[str] = None

    @field_validator("title")
    @classmethod
    def title_not_blank_if_provided(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            stripped = v.strip()
            if not stripped:
                raise ValueError("Task title cannot be blank")
            return stripped
        return v

    @field_validator("priority")
    @classmethod
    def priority_valid_if_provided(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v_lower = v.lower().strip()
            if v_lower not in {"low", "medium", "high"}:
                raise ValueError("Priority must be one of: 'low', 'medium', 'high'")
            return v_lower
        return v

class TaskResponse(BaseModel):
    id: int
    title: str
    priority: str
    due_date: Optional[str]
    status: str
    project_id: int

    class Config:
        from_attributes = True

class QuickAddTask(BaseModel):
    description: str
    project_id: int

    @field_validator("description")
    @classmethod
    def description_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Description cannot be empty")
        return v

# Statistics Schema
class ProjectStatusStats(BaseModel):
    project_id: int
    project_title: str
    total_tasks: int
    todo_count: int
    in_progress_count: int
    completed_count: int