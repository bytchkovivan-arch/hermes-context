from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class UserProfileIn(BaseModel):
    display_name: Optional[str] = None
    birth_year: Optional[int] = Field(default=None, ge=1900, le=2100)
    sex_at_birth: Optional[str] = None
    height_cm: Optional[float] = Field(default=None, gt=0, le=250)
    preferred_units: str = "metric"
    goals: List[str] = []
    activity_level: Optional[str] = None
    sleep_schedule: Optional[str] = None
    preferences: Dict[str, Any] = {}

class LongevityGoalIn(BaseModel):
    category: str
    title: str
    target_value: Optional[float] = None
    unit: Optional[str] = None
    target_date: Optional[date] = None
    notes: Optional[str] = None

class DailyCheckInIn(BaseModel):
    checkin_date: date
    energy: Optional[int] = Field(default=None, ge=1, le=10)
    mood: Optional[int] = Field(default=None, ge=1, le=10)
    stress: Optional[int] = Field(default=None, ge=1, le=10)
    subjective_sleep: Optional[int] = Field(default=None, ge=1, le=10)
    recovery: Optional[int] = Field(default=None, ge=1, le=10)
    notes: Optional[str] = None

class HealthMetricIn(BaseModel):
    metric_type: str
    value: float
    unit: str
    measured_at: datetime
    source: str = "manual"
    source_detail: Optional[str] = None
    quality: str = "user_entered"
    notes: Optional[str] = None


class LifeCalendarIn(BaseModel):
    event_date: date
    title: str
    category: str = "personal"
    details: Optional[str] = None
    impact_rating: Optional[int] = Field(default=None, ge=1, le=10)

class LongevityHabitIn(BaseModel):
    title: str
    category: str = "wellbeing"
    frequency: str = "daily"
    target_per_week: int = Field(default=7, ge=1, le=7)
    active: bool = True

class HabitLogIn(BaseModel):
    habit_id: int
    log_date: date
    completed: bool = True
    note: Optional[str] = None

class WeeklyReviewIn(BaseModel):
    week_start: date
    week_end: date
    summary: str
    highlights: List[str] = []
    focus_areas: List[str] = []

class ActionPlanIn(BaseModel):
    plan_date: date
    title: str
    description: Optional[str] = None
    category: str = "wellbeing"
    priority: int = Field(default=2, ge=1, le=3)
    status: str = "planned"
    source: str = "user"


class UserReminderIn(BaseModel):
    title: str
    message: Optional[str] = None
    reminder_type: str = "habit"
    reminder_time: str = Field(pattern=r"^([01]\\d|2[0-3]):[0-5]\\d$")
    weekdays: List[int] = Field(default_factory=list)
    enabled: bool = True


class NutritionDiaryIn(BaseModel):
    entry_date: date
    meal_type: str = Field(default="snack", pattern="^(breakfast|lunch|dinner|snack)$")
    food_name: str = Field(min_length=1, max_length=200)
    portion_g: float = Field(default=100, gt=0, le=5000)
    calories: float = Field(default=0, ge=0)
    protein_g: float = Field(default=0, ge=0)
    fat_g: float = Field(default=0, ge=0)
    carbs_g: float = Field(default=0, ge=0)
    source: str = "manual"
    notes: Optional[str] = None
