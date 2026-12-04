"""Goals & Nutrition module — MVP structure (free in current release).

This module stores user-defined goals, nutrition preferences and food restrictions.
It does not diagnose conditions or prescribe therapeutic diets.
"""
from datetime import date
from typing import Optional, List
from pydantic import BaseModel, Field


class UserGoal(BaseModel):
    goal_type: str = Field(..., description="weight, body_fat, muscle, waist, calories, protein, sleep, activity, custom")
    target_value: float
    unit: str
    target_date: Optional[date] = None
    notes: Optional[str] = None


class NutritionProfile(BaseModel):
    preferred_cuisines: List[str] = Field(default_factory=list)
    meals_per_day: int = Field(default=3, ge=1, le=8)
    daily_calorie_target: Optional[int] = Field(default=None, ge=500, le=10000)
    protein_g: Optional[int] = Field(default=None, ge=0, le=1000)
    fat_g: Optional[int] = Field(default=None, ge=0, le=1000)
    carbs_g: Optional[int] = Field(default=None, ge=0, le=1500)
    budget_per_day: Optional[float] = Field(default=None, ge=0)
    notes: Optional[str] = None


class FoodRestrictions(BaseModel):
    excluded_foods: List[str] = Field(default_factory=list)
    allergies: List[str] = Field(default_factory=list)
    intolerances: List[str] = Field(default_factory=list)
    dietary_pattern: Optional[str] = None
    doctor_guidance_text: Optional[str] = None
    doctor_guidance_structured: List[str] = Field(default_factory=list)


class MealPlanRequest(BaseModel):
    date_from: date
    days: int = Field(default=7, ge=1, le=31)
    cuisine: Optional[str] = None
    budget_per_day: Optional[float] = None
    variety_level: str = Field(default="balanced", description="simple, balanced, varied")
    user_notes: Optional[str] = None


class NutritionAIStatus(BaseModel):
    enabled: bool = True
    menu_generation_available: bool = False
    photo_food_recognition_available: bool = False
    note: str = "MVP data structures are enabled. AI menu generation and photo recognition will be connected in a later iteration."
