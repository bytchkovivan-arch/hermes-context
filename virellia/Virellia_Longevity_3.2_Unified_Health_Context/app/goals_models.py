"""SQLAlchemy persistence models for user goals and nutrition profile."""
from sqlalchemy import Column, Integer, String, Float, Date, Text, JSON
from .database import Base


class GoalRecord(Base):
    __tablename__ = "user_goals"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    goal_type = Column(String, nullable=False)
    target_value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    target_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    status = Column(String, default="active", nullable=False)


class NutritionProfileRecord(Base):
    __tablename__ = "nutrition_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    preferred_cuisines = Column(JSON, default=list, nullable=False)
    meals_per_day = Column(Integer, default=3, nullable=False)
    daily_calorie_target = Column(Integer, nullable=True)
    protein_g = Column(Integer, nullable=True)
    fat_g = Column(Integer, nullable=True)
    carbs_g = Column(Integer, nullable=True)
    budget_per_day = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)


class FoodRestrictionRecord(Base):
    __tablename__ = "food_restrictions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    excluded_foods = Column(JSON, default=list, nullable=False)
    allergies = Column(JSON, default=list, nullable=False)
    intolerances = Column(JSON, default=list, nullable=False)
    dietary_pattern = Column(String, nullable=True)
    doctor_guidance_text = Column(Text, nullable=True)
    doctor_guidance_structured = Column(JSON, default=list, nullable=False)
