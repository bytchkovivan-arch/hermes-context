from datetime import datetime
from pydantic import BaseModel, Field

class JournalCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = ""
    mood: str = "neutral"

class JournalUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = ""
    mood: str = "neutral"
    expected_version: int = Field(ge=1)

class JournalOut(JournalCreate):
    id: int
    version: int = 1
    updated_at: datetime | None = None
    occurred_at: datetime
    class Config:
        from_attributes = True

class FoodCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    calories: float = Field(default=0, ge=0)
    protein_g: float = Field(default=0, ge=0)
    fat_g: float = Field(default=0, ge=0)
    carbs_g: float = Field(default=0, ge=0)

class FoodUpdate(FoodCreate):
    expected_version: int = Field(ge=1)

class FoodOut(FoodCreate):
    id: int
    version: int = 1
    updated_at: datetime | None = None
    occurred_at: datetime
    class Config:
        from_attributes = True


class HealthMeasurementCreate(BaseModel):
    metric: str
    value: float
    unit: str
    observed_at: datetime
    source: str = "manual"
    source_record_id: str | None = None
    quality: str | None = None
    metadata_json: str | None = None


class HealthMeasurementOut(HealthMeasurementCreate):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True
