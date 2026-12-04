from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Text, JSON, Boolean
from .database import Base

class UserProfileRecord(Base):
    __tablename__ = "user_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    display_name = Column(String, nullable=True)
    birth_year = Column(Integer, nullable=True)
    sex_at_birth = Column(String, nullable=True)
    height_cm = Column(Float, nullable=True)
    preferred_units = Column(String, default="metric")
    goals = Column(JSON, default=list)
    activity_level = Column(String, nullable=True)
    sleep_schedule = Column(String, nullable=True)
    preferences = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class LongevityGoalRecord(Base):
    __tablename__ = "longevity_goals"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    category = Column(String, nullable=False)
    title = Column(String, nullable=False)
    target_value = Column(Float, nullable=True)
    unit = Column(String, nullable=True)
    target_date = Column(Date, nullable=True)
    status = Column(String, default="active")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class DailyCheckInRecord(Base):
    __tablename__ = "daily_checkins"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    checkin_date = Column(Date, nullable=False, index=True)
    energy = Column(Integer, nullable=True)
    mood = Column(Integer, nullable=True)
    stress = Column(Integer, nullable=True)
    subjective_sleep = Column(Integer, nullable=True)
    recovery = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class HealthMetricRecord(Base):
    __tablename__ = "health_metrics"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    metric_type = Column(String, nullable=False, index=True)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    measured_at = Column(DateTime, nullable=False, index=True)
    source = Column(String, default="manual")
    source_detail = Column(String, nullable=True)
    quality = Column(String, default="user_entered")
    notes = Column(Text, nullable=True)

class LongevityRecommendationRecord(Base):
    __tablename__ = "longevity_recommendations"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    category = Column(String, nullable=False)
    status = Column(String, default="suggested")
    rationale = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class LifeCalendarRecord(Base):
    __tablename__ = "life_calendar"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    event_date = Column(Date, nullable=False, index=True)
    title = Column(String, nullable=False)
    category = Column(String, default="personal")
    details = Column(Text, nullable=True)
    impact_rating = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class LongevityHabitRecord(Base):
    __tablename__ = "longevity_habits"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=False)
    category = Column(String, default="wellbeing")
    frequency = Column(String, default="daily")
    target_per_week = Column(Integer, default=7)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class HabitLogRecord(Base):
    __tablename__ = "habit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    habit_id = Column(Integer, index=True, nullable=False)
    log_date = Column(Date, nullable=False, index=True)
    completed = Column(Boolean, default=True)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class WeeklyReviewRecord(Base):
    __tablename__ = "weekly_reviews"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    week_start = Column(Date, nullable=False, index=True)
    week_end = Column(Date, nullable=False)
    summary = Column(Text, nullable=False)
    highlights = Column(JSON, default=list)
    focus_areas = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

class ActionPlanRecord(Base):
    __tablename__ = "longevity_action_plans"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    plan_date = Column(Date, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String, default="wellbeing")
    priority = Column(Integer, default=2)
    status = Column(String, default="planned")
    source = Column(String, default="user")
    created_at = Column(DateTime, default=datetime.utcnow)


class UserReminderRecord(Base):
    __tablename__ = "user_reminders"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=True)
    reminder_type = Column(String, default="habit")
    reminder_time = Column(String, nullable=False)
    weekdays = Column(JSON, default=list)
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class NutritionDiaryRecord(Base):
    __tablename__ = "nutrition_diary"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    entry_date = Column(Date, nullable=False, index=True)
    meal_type = Column(String, default="snack")
    food_name = Column(String, nullable=False)
    portion_g = Column(Float, default=100)
    calories = Column(Float, default=0)
    protein_g = Column(Float, default=0)
    fat_g = Column(Float, default=0)
    carbs_g = Column(Float, default=0)
    source = Column(String, default="manual")  # manual, photo_estimate, imported
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
