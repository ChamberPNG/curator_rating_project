from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

class CuratorCreate(BaseModel):
    full_name: str = Field(..., example="Иванов Иван Иванович")
    department: str = Field(..., example="Кафедра информатики")
    group_name: str = Field(..., example="ИВТ-21")

class CuratorOut(CuratorCreate):
    id: int

    class Config:
        from_attributes = True

class CriterionCreate(BaseModel):
    title: str = Field(..., example="Проведение кураторского часа")
    base_points: float = Field(..., gt=0, example=10.0)
    weight: float = Field(default=1.0, gt=0, example=1.5)

class CriterionOut(CriterionCreate):
    id: int

    class Config:
        from_attributes = True

class ActivityCreate(BaseModel):
    curator_id: int
    criterion_id: int
    description: str = Field(..., example="Проведён кураторский час по адаптации первокурсников")

class ActivityStatusUpdate(BaseModel):
    status: Literal["approved", "rejected"]

class ActivityOut(BaseModel):
    id: int
    curator_id: int
    criterion_id: int
    description: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class CuratorRatingItem(BaseModel):
    rank: int
    curator_id: int
    full_name: str
    department: str
    group_name: str
    approved_activities: int
    total_score: float
    
class CuratorUpdate(BaseModel):
    full_name: str | None = Field(default=None, example="Иванов Иван Иванович")
    department: str | None = Field(default=None, example="Кафедра информатики")
    group_name: str | None = Field(default=None, example="ИВТ-21")

class CriterionUpdate(BaseModel):
    title: str | None = Field(default=None, example="Проведение кураторского часа")
    base_points: float | None = Field(default=None, gt=0, example=10.0)
    weight: float | None = Field(default=None, gt=0, example=1.5)

class ActivityUpdate(BaseModel):
    curator_id: int | None = None
    criterion_id: int | None = None
    description: str | None = Field(default=None, example="Новое описание проведённого мероприятия")
