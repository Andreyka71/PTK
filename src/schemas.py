from pydantic import BaseModel, Field
from datetime import date
from typing import List, Optional

class PlanCreate(BaseModel):
    period_start: date
    period_end: date
    workshop_id: int
    product_id: int
    planned_volume_tons: float = Field(gt=0, description="Объем должен быть больше нуля")

class PlanBatchCreate(BaseModel):
    plans: List[PlanCreate]

class PlanResponse(PlanCreate):
    id: int
    status: str
    class Config:
        from_attributes = True

class PlanUpdate(BaseModel):
    planned_volume_tons: Optional[float] = Field(None, gt=0, description="Новый объем, если нужно изменить")
    status: Optional[str] = Field(None, description="Новый статус (draft, approved, rejected)")