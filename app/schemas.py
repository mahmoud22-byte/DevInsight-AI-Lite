from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

PriorityType = Literal["Low", "Medium", "High"]
StatusType = Literal["Open", "In Progress", "Resolved", "Closed"]
RoleType = Literal["reporter", "developer", "admin"]


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    role: RoleType = "reporter"


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    name: str
    email: EmailStr
    role: RoleType


class IssueCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    description: str = Field(..., min_length=1, max_length=2000)
    priority: PriorityType = "Medium"
    reporter_id: int = Field(..., gt=0)
    assignee_id: int | None = Field(default=None, gt=0)


class IssueUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, min_length=1, max_length=2000)
    priority: PriorityType | None = None
    status: StatusType | None = None
    assignee_id: int | None = Field(default=None, gt=0)
    changed_by: int | None = Field(default=None, gt=0)


class IssueHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    history_id: int
    changed_by: int
    old_status: str
    new_status: str
    changed_at: datetime


class IssueRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    issue_id: int
    title: str
    description: str
    priority: PriorityType
    status: StatusType
    reporter_id: int
    assignee_id: int | None
    created_at: datetime
