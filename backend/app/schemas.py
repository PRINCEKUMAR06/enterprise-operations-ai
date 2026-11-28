from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

Role = Literal["admin", "engineer", "viewer"]
Severity = Literal["low", "medium", "high", "critical"]

class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class UserOut(BaseModel):
    id: int
    email: str
    role: Role
    model_config = ConfigDict(from_attributes=True)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class WorkItemIn(BaseModel):
    title: str = Field(min_length=4, max_length=160)
    description: str = Field(min_length=8, max_length=4000)
    severity: Severity = "medium"

class WorkItemOut(BaseModel):
    id: int
    title: str
    description: str
    severity: Severity
    status: str
    created_by_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ProposalOut(BaseModel):
    id: int
    work_item_id: int
    summary: str
    rationale: str
    suggested_action: str
    status: str
    created_by_id: int
    decided_by_id: int | None
    decision_note: str | None
    created_at: datetime
    decided_at: datetime | None
    model_config = ConfigDict(from_attributes=True)

class DecisionIn(BaseModel):
    decision: Literal["approved", "rejected"]
    note: str = Field(default="", max_length=1000)
