from . import schemas
from datetime import date, datetime, timezone, timedelta
from fastapi import HTTPException, FastAPI, Depends, Header
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .goals_models import GoalRecord, NutritionProfileRecord, FoodRestrictionRecord
from .goals_nutrition import UserGoal, NutritionProfile, FoodRestrictions
from .models import JournalEntry, FoodEntry
from .schemas import JournalCreate, JournalOut, JournalUpdate, FoodCreate, FoodOut, FoodUpdate
from .longevity_models import UserProfileRecord, LongevityGoalRecord, DailyCheckInRecord, HealthMetricRecord, LongevityRecommendationRecord, LifeCalendarRecord, LongevityHabitRecord, HabitLogRecord, WeeklyReviewRecord, ActionPlanRecord, UserReminderRecord, NutritionDiaryRecord
from .longevity_schemas import UserProfileIn, LongevityGoalIn, DailyCheckInIn, HealthMetricIn, LifeCalendarIn, LongevityHabitIn, HabitLogIn, WeeklyReviewIn, ActionPlanIn, UserReminderIn, NutritionDiaryIn

from .auth_models import AccountRecord
from .sync_models import IdempotencyRecord
import json
Base.metadata.create_all(bind=engine)  # MVP convenience; use Alembic migrations for production
app = FastAPI(title="Virellia Longevity API", version="1.0.0")



@app.get("/api/sync/status")
def sync_status(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Returns account-scoped server sync health; does not imply all local records are uploaded."""
    account = _account_from_bearer(authorization, db)
    return {"ok": True, "account_id": account.id, "server_time": datetime.now(timezone.utc).isoformat(),
            "supported_resources": ["journal", "nutrition_diary", "profile", "goals", "checkins", "metrics"]}

@app.get("/health")
def health():
    return {"status": "ok", "app": "LifeLog", "version": "0.1.0"}

def _cached_idempotent_response(account, key, method, path, db):
    if not key:
        return None
    record = db.query(IdempotencyRecord).filter_by(account_id=str(account.id), key=key).first()
    if record:
        if record.method != method or record.path != path:
            raise HTTPException(status_code=409, detail="Idempotency key reused for a different request")
        return json.loads(record.response_json)
    return None

def _store_idempotent_response(account, key, method, path, payload, db):
    if key:
        db.add(IdempotencyRecord(account_id=str(account.id), key=key, method=method, path=path,
                                 response_json=json.dumps(payload, default=str)))
        db.commit()

@app.get("/journal", response_model=list[JournalOut])
def list_journal(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    return db.query(JournalEntry).filter(JournalEntry.user_id == str(account.id)).order_by(JournalEntry.occurred_at.desc()).limit(100).all()

@app.post("/journal", response_model=JournalOut)
def create_journal(entry: JournalCreate, authorization: str | None = Header(default=None), idempotency_key: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    cached = _cached_idempotent_response(account, idempotency_key, "POST", "/journal", db)
    if cached is not None: return cached
    obj = JournalEntry(user_id=str(account.id), title=entry.title, body=entry.body, mood=entry.mood)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    payload = JournalOut.model_validate(obj).model_dump(mode="json")
    _store_idempotent_response(account, idempotency_key, "POST", "/journal", payload, db)
    return payload

@app.put("/journal/{entry_id}", response_model=JournalOut)
def update_journal(entry_id: int, entry: JournalUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    obj = db.query(JournalEntry).filter(JournalEntry.id == entry_id, JournalEntry.user_id == str(account.id)).first()
    if not obj: raise HTTPException(status_code=404, detail="Journal entry not found")
    if obj.version != entry.expected_version: raise HTTPException(status_code=409, detail={"code":"version_conflict","current_version":obj.version})
    obj.title, obj.body, obj.mood = entry.title, entry.body, entry.mood
    obj.version += 1
    obj.updated_at = datetime.now(timezone.utc)
    db.commit(); db.refresh(obj)
    return obj

@app.delete("/journal/{entry_id}")
def delete_journal(entry_id: int, expected_version: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    obj = db.query(JournalEntry).filter(JournalEntry.id == entry_id, JournalEntry.user_id == str(account.id)).first()
    if not obj: raise HTTPException(status_code=404, detail="Journal entry not found")
    if obj.version != expected_version: raise HTTPException(status_code=409, detail={"code":"version_conflict","current_version":obj.version})
    db.delete(obj); db.commit()
    return {"deleted":True,"id":entry_id}

@app.get("/food", response_model=list[FoodOut])
def list_food(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    return db.query(FoodEntry).filter(FoodEntry.user_id == str(account.id)).order_by(FoodEntry.occurred_at.desc()).limit(100).all()

@app.post("/food", response_model=FoodOut)
def create_food(entry: FoodCreate, authorization: str | None = Header(default=None), idempotency_key: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    cached = _cached_idempotent_response(account, idempotency_key, "POST", "/food", db)
    if cached is not None: return cached
    obj = FoodEntry(user_id=str(account.id), **entry.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    payload = FoodOut.model_validate(obj).model_dump(mode="json")
    _store_idempotent_response(account, idempotency_key, "POST", "/food", payload, db)
    return payload

@app.put("/food/{entry_id}", response_model=FoodOut)
def update_food(entry_id: int, entry: FoodUpdate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    obj = db.query(FoodEntry).filter(FoodEntry.id == entry_id, FoodEntry.user_id == str(account.id)).first()
    if not obj: raise HTTPException(status_code=404, detail="Food entry not found")
    if obj.version != entry.expected_version: raise HTTPException(status_code=409, detail={"code":"version_conflict","current_version":obj.version})
    for field in ("name","calories","protein_g","fat_g","carbs_g"): setattr(obj,field,getattr(entry,field))
    obj.version += 1; obj.updated_at = datetime.now(timezone.utc)
    db.commit(); db.refresh(obj)
    return obj

@app.delete("/food/{entry_id}")
def delete_food(entry_id: int, expected_version: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    obj = db.query(FoodEntry).filter(FoodEntry.id == entry_id, FoodEntry.user_id == str(account.id)).first()
    if not obj: raise HTTPException(status_code=404, detail="Food entry not found")
    if obj.version != expected_version: raise HTTPException(status_code=409, detail={"code":"version_conflict","current_version":obj.version})
    db.delete(obj); db.commit()
    return {"deleted":True,"id":entry_id}

@app.get("/features")
def features():
    return {
        "free_for_mvp": True,
        "photo_food_recognition_future_paid": True,
        "ad_free_mode_future_paid": True,
        "advertising_slots_enabled": False,
        "auth_methods_planned": ["phone_sms", "google", "apple"],
        "health_integrations_planned": ["garmin", "apple_health", "health_connect", "provider_api", "file_import"]
    }


# --- Goals, Nutrition Profile & Food Restrictions (MVP) ---
from sqlalchemy.orm import Session
from fastapi import HTTPException, Depends, HTTPException
from .database import get_db


@app.get("/api/goals")
def list_goals(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    return db.query(GoalRecord).filter(GoalRecord.user_id == user_id).order_by(GoalRecord.id.desc()).all()


@app.post("/api/goals")
def create_goal(goal: UserGoal, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = GoalRecord(
        user_id=user_id, goal_type=goal.goal_type, target_value=goal.target_value,
        unit=goal.unit, target_date=goal.target_date, notes=goal.notes
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.delete("/api/goals/{goal_id}")
def delete_goal(goal_id: int, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(GoalRecord).filter(GoalRecord.id == goal_id, GoalRecord.user_id == user_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Goal not found")
    db.delete(record)
    db.commit()
    return {"ok": True}


@app.get("/api/nutrition/profile")
def get_nutrition_profile(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(NutritionProfileRecord).filter(NutritionProfileRecord.user_id == user_id).first()
    if not record:
        return NutritionProfile().model_dump()
    return {
        "preferred_cuisines": record.preferred_cuisines or [],
        "meals_per_day": record.meals_per_day,
        "daily_calorie_target": record.daily_calorie_target,
        "protein_g": record.protein_g, "fat_g": record.fat_g, "carbs_g": record.carbs_g,
        "budget_per_day": record.budget_per_day, "notes": record.notes
    }


@app.put("/api/nutrition/profile")
def save_nutrition_profile(profile: NutritionProfile, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(NutritionProfileRecord).filter(NutritionProfileRecord.user_id == user_id).first()
    data = profile.model_dump()
    if not record:
        record = NutritionProfileRecord(user_id=user_id)
        db.add(record)
    for key, value in data.items():
        setattr(record, key, value)
    db.commit()
    db.refresh(record)
    return {"ok": True, "profile": data}


@app.get("/api/nutrition/restrictions")
def get_food_restrictions(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(FoodRestrictionRecord).filter(FoodRestrictionRecord.user_id == user_id).first()
    if not record:
        return FoodRestrictions().model_dump()
    return {
        "excluded_foods": record.excluded_foods or [], "allergies": record.allergies or [],
        "intolerances": record.intolerances or [], "dietary_pattern": record.dietary_pattern,
        "doctor_guidance_text": record.doctor_guidance_text,
        "doctor_guidance_structured": record.doctor_guidance_structured or []
    }


@app.put("/api/nutrition/restrictions")
def save_food_restrictions(restrictions: FoodRestrictions, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(FoodRestrictionRecord).filter(FoodRestrictionRecord.user_id == user_id).first()
    data = restrictions.model_dump()
    if not record:
        record = FoodRestrictionRecord(user_id=user_id)
        db.add(record)
    for key, value in data.items():
        setattr(record, key, value)
    db.commit()
    db.refresh(record)
    return {"ok": True, "restrictions": data}


# --- Virellia Longevity Product Foundation API ---
@app.get("/api/longevity/profile")
def get_longevity_profile(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(UserProfileRecord).filter(UserProfileRecord.user_id == user_id).first()
    if not record:
        return {"user_id": user_id, "profile_complete": False}
    return {k: getattr(record, k) for k in ["user_id", "display_name", "birth_year", "sex_at_birth", "height_cm", "preferred_units", "goals", "activity_level", "sleep_schedule", "preferences"]} | {"profile_complete": True}

@app.put("/api/longevity/profile")
def save_longevity_profile(profile: UserProfileIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(UserProfileRecord).filter(UserProfileRecord.user_id == user_id).first()
    if not record:
        record = UserProfileRecord(user_id=user_id)
        db.add(record)
    for k, v in profile.model_dump().items():
        setattr(record, k, v)
    db.commit()
    db.refresh(record)
    return {"ok": True, "profile_complete": True}

@app.get("/api/longevity/goals")
def list_longevity_goals(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    return db.query(LongevityGoalRecord).filter(LongevityGoalRecord.user_id == user_id).order_by(LongevityGoalRecord.id.desc()).all()

@app.post("/api/longevity/goals")
def create_longevity_goal(goal: LongevityGoalIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = LongevityGoalRecord(user_id=user_id, **goal.model_dump())
    db.add(record); db.commit(); db.refresh(record)
    return record

@app.get("/api/longevity/checkins")
def list_checkins(user_id: str = "demo-user", limit: int = 30, db: Session = Depends(get_db)):
    return db.query(DailyCheckInRecord).filter(DailyCheckInRecord.user_id == user_id).order_by(DailyCheckInRecord.checkin_date.desc()).limit(min(limit, 100)).all()

@app.post("/api/longevity/checkins")
def save_checkin(entry: DailyCheckInIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(DailyCheckInRecord).filter(DailyCheckInRecord.user_id == user_id, DailyCheckInRecord.checkin_date == entry.checkin_date).first()
    if not record:
        record = DailyCheckInRecord(user_id=user_id, checkin_date=entry.checkin_date); db.add(record)
    for k, v in entry.model_dump().items():
        setattr(record, k, v)
    db.commit(); db.refresh(record)
    return record

@app.get("/api/longevity/metrics")
def list_health_metrics(user_id: str = "demo-user", metric_type: str | None = None, limit: int = 100, db: Session = Depends(get_db)):
    q = db.query(HealthMetricRecord).filter(HealthMetricRecord.user_id == user_id)
    if metric_type: q = q.filter(HealthMetricRecord.metric_type == metric_type)
    return q.order_by(HealthMetricRecord.measured_at.desc()).limit(min(limit, 500)).all()

@app.post("/api/longevity/metrics")
def add_health_metric(metric: HealthMetricIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = HealthMetricRecord(user_id=user_id, **metric.model_dump())
    db.add(record); db.commit(); db.refresh(record)
    return record

@app.get("/api/longevity/today")
def longevity_today(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    from datetime import date
    profile = db.query(UserProfileRecord).filter(UserProfileRecord.user_id == user_id).first()
    checkin = db.query(DailyCheckInRecord).filter(DailyCheckInRecord.user_id == user_id, DailyCheckInRecord.checkin_date == date.today()).first()
    metrics = db.query(HealthMetricRecord).filter(HealthMetricRecord.user_id == user_id).order_by(HealthMetricRecord.measured_at.desc()).limit(10).all()
    return {
        "profile_complete": bool(profile),
        "checkin": {k: getattr(checkin, k) for k in ["checkin_date", "energy", "mood", "stress", "subjective_sleep", "recovery", "notes"]} if checkin else None,
        "metrics": [{"metric_type": m.metric_type, "value": m.value, "unit": m.unit, "measured_at": m.measured_at, "source": m.source, "quality": m.quality} for m in metrics],
        "message": "Нет подключённых/введённых измерений" if not metrics else "Показаны сохранённые пользовательские данные",
        "score": None
    }


# --- Virellia 0.7 Daily Longevity Core ---
@app.get("/api/longevity/calendar")
def list_life_calendar(user_id: str = "demo-user", start: date | None = None, end: date | None = None, db: Session = Depends(get_db)):
    q = db.query(LifeCalendarRecord).filter(LifeCalendarRecord.user_id == user_id)
    if start: q = q.filter(LifeCalendarRecord.event_date >= start)
    if end: q = q.filter(LifeCalendarRecord.event_date <= end)
    return q.order_by(LifeCalendarRecord.event_date.desc()).limit(500).all()

@app.post("/api/longevity/calendar")
def add_life_calendar_event(event: LifeCalendarIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = LifeCalendarRecord(user_id=user_id, **event.model_dump())
    db.add(record); db.commit(); db.refresh(record); return record

@app.get("/api/longevity/habits")
def list_longevity_habits(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    return db.query(LongevityHabitRecord).filter(LongevityHabitRecord.user_id == user_id).order_by(LongevityHabitRecord.id.desc()).all()

@app.post("/api/longevity/habits")
def add_longevity_habit(habit: LongevityHabitIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = LongevityHabitRecord(user_id=user_id, **habit.model_dump())
    db.add(record); db.commit(); db.refresh(record); return record

@app.post("/api/longevity/habit-logs")
def log_habit(entry: HabitLogIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    habit = db.query(LongevityHabitRecord).filter(LongevityHabitRecord.id == entry.habit_id, LongevityHabitRecord.user_id == user_id).first()
    if not habit: raise HTTPException(status_code=404, detail="Habit not found")
    record = db.query(HabitLogRecord).filter(HabitLogRecord.user_id == user_id, HabitLogRecord.habit_id == entry.habit_id, HabitLogRecord.log_date == entry.log_date).first()
    if not record: record = HabitLogRecord(user_id=user_id, habit_id=entry.habit_id, log_date=entry.log_date); db.add(record)
    record.completed = entry.completed; record.note = entry.note
    db.commit(); db.refresh(record); return record

@app.get("/api/longevity/habit-logs")
def list_habit_logs(user_id: str = "demo-user", start: date | None = None, end: date | None = None, db: Session = Depends(get_db)):
    q = db.query(HabitLogRecord).filter(HabitLogRecord.user_id == user_id)
    if start: q = q.filter(HabitLogRecord.log_date >= start)
    if end: q = q.filter(HabitLogRecord.log_date <= end)
    return q.order_by(HabitLogRecord.log_date.desc()).limit(500).all()

@app.get("/api/longevity/weekly-trends")
def weekly_trends(user_id: str = "demo-user", weeks: int = 8, db: Session = Depends(get_db)):
    from datetime import timedelta
    today = date.today(); start = today - timedelta(days=min(max(weeks, 1), 12)*7)
    entries = db.query(DailyCheckInRecord).filter(DailyCheckInRecord.user_id == user_id, DailyCheckInRecord.checkin_date >= start).order_by(DailyCheckInRecord.checkin_date.asc()).all()
    grouped = {}
    for e in entries:
        monday = e.checkin_date - timedelta(days=e.checkin_date.weekday())
        g = grouped.setdefault(monday.isoformat(), {"week_start": monday.isoformat(), "days_logged": 0, "energy": [], "mood": [], "stress": [], "sleep": [], "recovery": []})
        g["days_logged"] += 1
        for key, attr in [("energy","energy"),("mood","mood"),("stress","stress"),("sleep","subjective_sleep"),("recovery","recovery")]:
            val = getattr(e, attr)
            if val is not None: g[key].append(val)
    result=[]
    for g in sorted(grouped.values(), key=lambda x:x["week_start"]):
        for key in ["energy","mood","stress","sleep","recovery"]:
            vals=g[key]; g[key+"_avg"]=round(sum(vals)/len(vals),1) if vals else None
            del g[key]
        result.append(g)
    return {"period_weeks": min(max(weeks,1),12), "weeks": result, "note": "Субъективные оценки 1–10; это наблюдение тренда, не медицинская оценка."}

@app.get("/api/longevity/weekly-review")
def get_weekly_review(user_id: str = "demo-user", week_start: date | None = None, db: Session = Depends(get_db)):
    q=db.query(WeeklyReviewRecord).filter(WeeklyReviewRecord.user_id == user_id)
    if week_start: q=q.filter(WeeklyReviewRecord.week_start == week_start)
    return q.order_by(WeeklyReviewRecord.week_start.desc()).limit(20).all()

@app.post("/api/longevity/weekly-review")
def save_weekly_review(review: WeeklyReviewIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record=db.query(WeeklyReviewRecord).filter(WeeklyReviewRecord.user_id == user_id, WeeklyReviewRecord.week_start == review.week_start).first()
    if not record: record=WeeklyReviewRecord(user_id=user_id, week_start=review.week_start); db.add(record)
    for k,v in review.model_dump().items(): setattr(record,k,v)
    db.commit(); db.refresh(record); return record

@app.get("/api/longevity/action-plan")
def list_action_plan(user_id: str = "demo-user", plan_date: date | None = None, db: Session = Depends(get_db)):
    q=db.query(ActionPlanRecord).filter(ActionPlanRecord.user_id == user_id)
    if plan_date: q=q.filter(ActionPlanRecord.plan_date == plan_date)
    return q.order_by(ActionPlanRecord.plan_date.desc(), ActionPlanRecord.priority.asc()).limit(100).all()

@app.post("/api/longevity/action-plan")
def add_action_plan_item(item: ActionPlanIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record=ActionPlanRecord(user_id=user_id, **item.model_dump())
    db.add(record); db.commit(); db.refresh(record); return record


@app.get("/api/longevity/reminders")
def list_user_reminders(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    return db.query(UserReminderRecord).filter(UserReminderRecord.user_id == user_id).order_by(UserReminderRecord.reminder_time.asc()).all()

@app.post("/api/longevity/reminders")
def create_user_reminder(reminder: UserReminderIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = UserReminderRecord(user_id=user_id, **reminder.model_dump())
    db.add(record); db.commit(); db.refresh(record); return record

@app.patch("/api/longevity/reminders/{reminder_id}")
def update_user_reminder(reminder_id: int, reminder: UserReminderIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(UserReminderRecord).filter(UserReminderRecord.id == reminder_id, UserReminderRecord.user_id == user_id).first()
    if not record: raise HTTPException(status_code=404, detail="Reminder not found")
    for key, value in reminder.model_dump().items(): setattr(record, key, value)
    db.commit(); db.refresh(record); return record

@app.delete("/api/longevity/reminders/{reminder_id}")
def delete_user_reminder(reminder_id: int, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(UserReminderRecord).filter(UserReminderRecord.id == reminder_id, UserReminderRecord.user_id == user_id).first()
    if not record: raise HTTPException(status_code=404, detail="Reminder not found")
    db.delete(record); db.commit(); return {"deleted": True}


@app.get("/api/nutrition/diary")
def list_nutrition_diary(user_id: str = "demo-user", entry_date: date | None = None, db: Session = Depends(get_db)):
    q = db.query(NutritionDiaryRecord).filter(NutritionDiaryRecord.user_id == user_id)
    if entry_date: q = q.filter(NutritionDiaryRecord.entry_date == entry_date)
    return q.order_by(NutritionDiaryRecord.created_at.desc()).limit(250).all()

@app.post("/api/nutrition/diary")
def create_nutrition_diary(entry: NutritionDiaryIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = NutritionDiaryRecord(user_id=user_id, **entry.model_dump())
    db.add(record); db.commit(); db.refresh(record); return record

@app.put("/api/nutrition/diary/{entry_id}")
def update_nutrition_diary(entry_id: int, entry: NutritionDiaryIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(NutritionDiaryRecord).filter(NutritionDiaryRecord.id == entry_id, NutritionDiaryRecord.user_id == user_id).first()
    if not record: raise HTTPException(status_code=404, detail="Food diary entry not found")
    for field, value in entry.model_dump().items(): setattr(record, field, value)
    db.commit(); db.refresh(record)
    return record

@app.delete("/api/nutrition/diary/{entry_id}")
def delete_nutrition_diary(entry_id: int, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    record = db.query(NutritionDiaryRecord).filter(NutritionDiaryRecord.id == entry_id, NutritionDiaryRecord.user_id == user_id).first()
    if not record: raise HTTPException(status_code=404, detail="Food diary entry not found")
    db.delete(record); db.commit(); return {"deleted": True}

@app.get("/api/nutrition/diary/daily-summary")
def nutrition_daily_summary(user_id: str = "demo-user", entry_date: date | None = None, db: Session = Depends(get_db)):
    target = entry_date or date.today()
    rows = db.query(NutritionDiaryRecord).filter(NutritionDiaryRecord.user_id == user_id, NutritionDiaryRecord.entry_date == target).all()
    return {"date": target.isoformat(), "entries": len(rows),
            "calories": round(sum(x.calories for x in rows), 1),
            "protein_g": round(sum(x.protein_g for x in rows), 1),
            "fat_g": round(sum(x.fat_g for x in rows), 1),
            "carbs_g": round(sum(x.carbs_g for x in rows), 1),
            "note": "Food and nutrient values are estimates entered by the user or imported; not medical advice."}


@app.get("/api/integrations/garmin/status")
def garmin_status(authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    imported = db.query(HealthMetricRecord).filter(HealthMetricRecord.user_id == user_id, HealthMetricRecord.source == "garmin").count()
    return {"provider": "Garmin", "connected": False, "mode": "manual_or_file_import_ready",
            "imported_metric_records": imported,
            "message": "Официальное подключение требует одобренного Garmin Health API доступа и OAuth-конфигурации."}

@app.post("/api/integrations/garmin/metrics")
def import_garmin_metric(metric: HealthMetricIn, authorization: str | None = Header(default=None), user_id: str | None = None, db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    user_id = str(account.id)
    payload = metric.model_dump()
    payload["source"] = "garmin"
    record = HealthMetricRecord(user_id=user_id, **payload)
    db.add(record); db.commit(); db.refresh(record)
    return {"imported": True, "record": record, "note": "Импорт API/CSV/FIT должен быть привязан к валидированному источнику в production."}


# --- Virellia 1.1 account/auth foundation ---
import os, hmac, hashlib, secrets, base64
from datetime import datetime, timezone, timedelta
from fastapi import Header
from pydantic import BaseModel, EmailStr, Field

AUTH_SECRET = os.getenv("VIRELLIA_AUTH_SECRET", "dev-only-change-this-secret-before-deployment")
TOKEN_TTL_HOURS = int(os.getenv("VIRELLIA_TOKEN_TTL_HOURS", "168"))

class RegisterIn(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=10, max_length=128)
    display_name: str = Field(default="", max_length=100)
    language: str = Field(default="ru", pattern="^(ru|en|zh)$")

class LoginIn(BaseModel):
    email: str
    password: str

def _password_hash(password: str, salt: bytes | None = None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 240000)
    return base64.urlsafe_b64encode(salt).decode() + "$" + base64.urlsafe_b64encode(digest).decode()

def _password_valid(password: str, encoded: str):
    try:
        salt_s, digest_s = encoded.split("$", 1)
        actual = _password_hash(password, base64.urlsafe_b64decode(salt_s + "==")).split("$", 1)[1]
        return hmac.compare_digest(actual, digest_s)
    except Exception:
        return False

def _token_for(account_id: int):
    exp = int((datetime.now(timezone.utc) + timedelta(hours=TOKEN_TTL_HOURS)).timestamp())
    payload = f"{account_id}.{exp}"
    sig = hmac.new(AUTH_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(f"{payload}.{sig}".encode()).decode().rstrip("=")

@app.post("/api/auth/register")
def register_account(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.strip().lower()
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        raise HTTPException(status_code=400, detail="Enter a valid email address")
    if db.query(AccountRecord).filter(AccountRecord.email == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    account = AccountRecord(email=email, display_name=data.display_name.strip(),
                           password_hash=_password_hash(data.password), preferred_language=data.language)
    db.add(account); db.commit(); db.refresh(account)
    return {"access_token": _token_for(account.id), "token_type": "bearer",
            "account": {"id": account.id, "email": account.email, "display_name": account.display_name,
                        "language": account.preferred_language}}

@app.post("/api/auth/login")
def login_account(data: LoginIn, db: Session = Depends(get_db)):
    account = db.query(AccountRecord).filter(AccountRecord.email == data.email.strip().lower()).first()
    if not account or not account.is_active or not _password_valid(data.password, account.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"access_token": _token_for(account.id), "token_type": "bearer",
            "account": {"id": account.id, "email": account.email, "display_name": account.display_name,
                        "language": account.preferred_language}}



def _account_from_bearer(authorization: str | None, db: Session):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Bearer token required")
    token = authorization[7:].strip()
    try:
        raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode()
        account_id_s, exp_s, sig = raw.split(".", 2)
        payload = f"{account_id_s}.{exp_s}"
        expected = hmac.new(AUTH_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected) or int(exp_s) < int(datetime.now(timezone.utc).timestamp()):
            raise ValueError()
        account = db.query(AccountRecord).filter(AccountRecord.id == int(account_id_s), AccountRecord.is_active == True).first()
        if not account: raise ValueError()
        return account
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.get("/api/auth/session")
def auth_session(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    # Basic token validation endpoint. Full protected-resource dependency is a required pre-launch hardening step.
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Bearer token required")
    token = authorization[7:].strip()
    try:
        raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode()
        account_id_s, exp_s, sig = raw.split(".", 2)
        payload = f"{account_id_s}.{exp_s}"
        expected = hmac.new(AUTH_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected) or int(exp_s) < int(datetime.now(timezone.utc).timestamp()):
            raise ValueError()
        account = db.query(AccountRecord).filter(AccountRecord.id == int(account_id_s), AccountRecord.is_active == True).first()
        if not account: raise ValueError()
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return {"account": {"id": account.id, "email": account.email, "display_name": account.display_name,
                        "language": account.preferred_language}}

@app.put("/api/auth/language")
def update_account_language(language: str, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if language not in {"ru", "en", "zh"}:
        raise HTTPException(status_code=400, detail="Supported languages: ru, en, zh")
    account = _account_from_bearer(authorization, db)
    account.preferred_language = language; db.commit()
    return {"ok": True, "language": language}




# --- Virellia 2.1: configurable AI gateway + nutrition analysis/review ---
import os
import base64
import json as _json
import urllib.request
from pydantic import BaseModel as _BaseModel, Field as _Field

class FoodPhotoAnalysisRequest(_BaseModel):
    image_data_base64: str = _Field(min_length=100, max_length=12_000_000)
    locale: str = "ru"
    meal_context: str | None = None

class FoodPhotoAnalysisResult(_BaseModel):
    foods: list[dict]
    total_portion_g: float
    total_calories: float
    protein_g: float
    fat_g: float
    carbs_g: float
    confidence: float
    caveats: list[str] = []
    provider: str
    model: str

def _ai_gateway_config():
    return {
        "base_url": os.getenv("VIRELLIA_AI_BASE_URL", "").rstrip("/"),
        "api_key": os.getenv("VIRELLIA_AI_API_KEY", ""),
        "model": os.getenv("VIRELLIA_AI_MODEL", ""),
        "provider": os.getenv("VIRELLIA_AI_PROVIDER", "openai-compatible"),
    }

def _run_vision_analysis(image_b64: str, locale: str, meal_context: str | None):
    cfg = _ai_gateway_config()
    if not cfg["base_url"] or not cfg["api_key"] or not cfg["model"]:
        raise HTTPException(status_code=503, detail={"code":"AI_GATEWAY_NOT_CONFIGURED","message":"Set VIRELLIA_AI_BASE_URL, VIRELLIA_AI_API_KEY and VIRELLIA_AI_MODEL on backend."})
    system_prompt = (
        "Estimate visible food composition and portion for nutrition logging. "
        "Return ONLY JSON with foods array (name, estimated_grams, calories, protein_g, fat_g, carbs_g, confidence), "
        "total_portion_g, total_calories, protein_g, fat_g, carbs_g, confidence, caveats. "
        "Do not diagnose health or claim precision. Flag hidden ingredients, oil, sauces and uncertainty. "
        "Estimates must be plausible, values non-negative, and confidence 0..1. "
        "Locale: "+locale+"; context: "+(meal_context or "none")
    )
    body = {
        "model": cfg["model"],
        "messages": [
            {"role":"system","content":system_prompt},
            {"role":"user","content":[
                {"type":"text","text":"Estimate this meal for a food diary. State uncertainty and approximate portion."},
                {"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+image_b64}}
            ]}
        ],
        "temperature":0.1
    }
    req=urllib.request.Request(cfg["base_url"]+"/chat/completions", data=_json.dumps(body).encode(), headers={"Authorization":"Bearer "+cfg["api_key"],"Content-Type":"application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req,timeout=45) as response:
            result=_json.loads(response.read().decode())
        content=result["choices"][0]["message"]["content"]
        parsed=_json.loads(content[content.find("{"):content.rfind("}")+1])
        return parsed, cfg["provider"], cfg["model"]
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail={"code":"AI_ANALYSIS_FAILED","message":"Vision provider response could not be parsed or reached.","reason":str(exc)[:180]})

@app.get("/api/nutrition/photo-analysis/status")
def food_photo_ai_status():
    cfg=_ai_gateway_config()
    return {"configured":bool(cfg["base_url"] and cfg["api_key"] and cfg["model"]), "provider":cfg["provider"], "model":cfg["model"] or None}

@app.post("/api/nutrition/photo-analysis")
def analyze_food_photo(payload: FoodPhotoAnalysisRequest, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account=_account_from_bearer(authorization,db)
    raw=payload.image_data_base64
    if "," in raw and raw.startswith("data:"): raw=raw.split(",",1)[1]
    try:
        decoded=base64.b64decode(raw,validate=True)
    except Exception:
        raise HTTPException(status_code=400,detail="Invalid base64 image")
    if len(decoded)>8_000_000: raise HTTPException(status_code=413,detail="Image exceeds 8 MB decoded limit")
    result,provider,model=_run_vision_analysis(raw,payload.locale,payload.meal_context)
    # Normalize and validate output before returning a review candidate.
    foods=result.get("foods",[])
    if not isinstance(foods,list) or not foods: raise HTTPException(status_code=502,detail="Provider returned no food items")
    def num(key):
        try: return max(0.0,float(result.get(key,0)))
        except Exception: return 0.0
    confidence=min(1.0,max(0.0,num("confidence")))
    for food in foods:
        if not isinstance(food,dict) or not str(food.get("name","")).strip():
            raise HTTPException(status_code=502,detail="Provider returned an invalid food item")
        for field in ("estimated_grams","calories","protein_g","fat_g","carbs_g"):
            try: food[field]=max(0.0,float(food.get(field,0)))
            except Exception: food[field]=0.0
        try: food["confidence"]=min(1.0,max(0.0,float(food.get("confidence",confidence))))
        except Exception: food["confidence"]=confidence
    return {"review_required":True,"foods":foods,"total_portion_g":num("total_portion_g"),
            "total_calories":num("total_calories"),"protein_g":num("protein_g"),"fat_g":num("fat_g"),
            "carbs_g":num("carbs_g"),"confidence":confidence,
            "caveats":result.get("caveats",["Оценка по изображению неточна; проверь состав и порцию."]),
            "provider":provider,"model":model,"user_id":str(account.id)}

class FoodPhotoSaveRequest(_BaseModel):
    entry_date: date
    meal_type: str = _Field(default="snack", pattern="^(breakfast|lunch|dinner|snack)$")
    food_name: str = _Field(min_length=1,max_length=200)
    portion_g: float = _Field(gt=0,le=5000)
    calories: float = _Field(ge=0)
    protein_g: float = _Field(ge=0)
    fat_g: float = _Field(ge=0)
    carbs_g: float = _Field(ge=0)
    notes: str | None = None

@app.post("/api/nutrition/photo-analysis/save")
def save_reviewed_photo_food(entry: FoodPhotoSaveRequest, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account=_account_from_bearer(authorization,db)
    record=NutritionDiaryRecord(user_id=str(account.id),source="ai_photo_reviewed",**entry.model_dump())
    db.add(record); db.commit(); db.refresh(record)
    return {"saved":True,"entry":record,"source":"ai_photo_reviewed","note":"Saved after user review; values remain estimates."}


@app.get("/api/longevity/health-history")
def health_history(period: str = "90d", authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Account-scoped check-in aggregation: weekly 90d, monthly 365d, quarterly 10y."""
    from datetime import timedelta
    account = _account_from_bearer(authorization, db)
    uid = str(account.id); today = date.today()
    config = {"90d": (90, "week", 13), "365d": (365, "month", 12), "10y": (3650, "quarter", 40)}
    if period not in config: raise HTTPException(status_code=400, detail="period must be 90d, 365d or 10y")
    days, granularity, limit = config[period]; start = today - timedelta(days=days)
    rows = db.query(DailyCheckInRecord).filter(DailyCheckInRecord.user_id == uid, DailyCheckInRecord.checkin_date >= start, DailyCheckInRecord.checkin_date <= today).order_by(DailyCheckInRecord.checkin_date.asc()).all()
    grouped = {}
    for r in rows:
        d = r.checkin_date
        if granularity == "week": key = (d - timedelta(days=d.weekday())).isoformat()
        elif granularity == "month": key = d.strftime("%Y-%m")
        else: key = f"{d.year}-Q{((d.month-1)//3)+1}"
        g = grouped.setdefault(key, {"period": key, "checkins": 0, "energy": [], "mood": [], "stress": [], "sleep": [], "recovery": []})
        g["checkins"] += 1
        for k, attr in [("energy","energy"),("mood","mood"),("stress","stress"),("sleep","subjective_sleep"),("recovery","recovery")]:
            v = getattr(r, attr)
            if v is not None: g[k].append(float(v))
    result=[]
    for g in sorted(grouped.values(), key=lambda x:x["period"]):
        for k in ["energy","mood","stress","sleep","recovery"]:
            vals=g[k]; g[k+"_avg"]=round(sum(vals)/len(vals),2) if vals else None; g[k+"_entries"]=len(vals); del g[k]
        result.append(g)
    return {"period":period,"granularity":granularity,"from":start.isoformat(),"to":today.isoformat(),"points":result,"metrics":["energy","mood","stress","sleep","recovery"],"note":"Показаны агрегаты пользовательских check-in, а не медицинские оценки. Пустые периоды не означают нулевые значения."}


@app.get("/api/longevity/personal-baselines")
def personal_baselines(days: int = 28, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Calculate descriptive personal baselines from available check-ins and metric records."""
    from datetime import timedelta
    account = _account_from_bearer(authorization, db)
    uid = str(account.id)
    window = min(max(days, 7), 90)
    today = date.today()
    start = today - timedelta(days=window - 1)
    checkins = db.query(DailyCheckInRecord).filter(
        DailyCheckInRecord.user_id == uid,
        DailyCheckInRecord.checkin_date >= start,
        DailyCheckInRecord.checkin_date <= today
    ).order_by(DailyCheckInRecord.checkin_date.asc()).all()

    metric_map = {
        "energy": ("energy", "баллов / 10", "Энергия"),
        "mood": ("mood", "баллов / 10", "Настроение"),
        "stress": ("stress", "баллов / 10", "Стресс"),
        "subjective_sleep": ("subjective_sleep", "баллов / 10", "Качество сна"),
        "recovery": ("recovery", "баллов / 10", "Восстановление"),
    }
    result = []
    for key, (attr, unit, label) in metric_map.items():
        values = [float(getattr(row, attr)) for row in checkins if getattr(row, attr) is not None]
        sorted_values = sorted(values)
        median = statistics.median(sorted_values) if sorted_values else None
        mean = round(statistics.mean(values), 2) if values else None
        variability = round(statistics.pstdev(values), 2) if len(values) >= 2 else None
        baseline_ready = len(values) >= 14
        latest = values[-1] if values else None
        difference = round(latest - median, 2) if latest is not None and median is not None else None
        result.append({
            "key": key, "label": label, "unit": unit, "samples": len(values),
            "window_days": window, "mean": mean, "median": median,
            "variability_sd": variability, "latest": latest,
            "difference_from_median": difference,
            "baseline_ready": baseline_ready,
            "status": "personal_baseline" if baseline_ready else ("insufficient_data" if values else "no_data"),
            "note": "Описательная личная база, не медицинская норма." if baseline_ready else "Для устойчивой личной базы нужно минимум 14 наблюдений."
        })
    return {
        "window_days": window, "from": start.isoformat(), "to": today.isoformat(),
        "checkin_days": len({row.checkin_date for row in checkins}),
        "metrics": result,
        "disclaimer": "Показатели основаны на дневнике самочувствия. Не являются диагностикой, медицинскими нормативами или прогнозом здоровья."
    }


@app.get("/api/longevity/health-intelligence")
def health_intelligence(days: int = 28, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Summarize recent check-in changes versus prior window and report cautious descriptive associations."""
    from datetime import timedelta
    account = _account_from_bearer(authorization, db)
    uid = str(account.id)
    window = min(max(days, 7), 90)
    today = date.today()
    recent_start = today - timedelta(days=window - 1)
    prior_start = recent_start - timedelta(days=window)
    rows = db.query(DailyCheckInRecord).filter(
        DailyCheckInRecord.user_id == uid,
        DailyCheckInRecord.checkin_date >= prior_start,
        DailyCheckInRecord.checkin_date <= today
    ).order_by(DailyCheckInRecord.checkin_date.asc()).all()
    attrs = {
        "energy": ("energy", "Энергия"),
        "mood": ("mood", "Настроение"),
        "stress": ("stress", "Стресс"),
        "sleep": ("subjective_sleep", "Качество сна"),
        "recovery": ("recovery", "Восстановление")
    }
    summaries = []
    for key, (attr, label) in attrs.items():
        recent = [float(getattr(r, attr)) for r in rows if r.checkin_date >= recent_start and getattr(r, attr) is not None]
        prior = [float(getattr(r, attr)) for r in rows if r.checkin_date < recent_start and getattr(r, attr) is not None]
        recent_avg = round(statistics.mean(recent), 2) if recent else None
        prior_avg = round(statistics.mean(prior), 2) if prior else None
        change = round(recent_avg - prior_avg, 2) if recent_avg is not None and prior_avg is not None else None
        summaries.append({
            "key": key, "label": label, "recent_samples": len(recent), "prior_samples": len(prior),
            "recent_average": recent_avg, "prior_average": prior_avg, "change": change,
            "interpretation": "Недостаточно данных для сравнения" if change is None else
                ("Среднее выше предыдущего периода" if change > 0 else ("Среднее ниже предыдущего периода" if change < 0 else "Среднее без изменений"))
        })
    return {
        "window_days": window, "recent_from": recent_start.isoformat(),
        "prior_from": prior_start.isoformat(), "to": today.isoformat(),
        "comparisons": summaries,
        "insight_note": "Сравнение описывает изменения в записях. Оно не устанавливает причины и может зависеть от полноты дневника, поездок, болезни и других обстоятельств."
    }


@app.post("/api/health-measurements", response_model=schemas.HealthMeasurementOut)
def create_health_measurement(payload: schemas.HealthMeasurementCreate, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    if not payload.metric.strip() or not payload.unit.strip() or not payload.source.strip():
        raise HTTPException(status_code=400, detail="metric, unit and source are required")
    if payload.source_record_id:
        existing = db.query(models.HealthMeasurement).filter(
            models.HealthMeasurement.user_id == str(account.id),
            models.HealthMeasurement.source == payload.source,
            models.HealthMeasurement.source_record_id == payload.source_record_id
        ).first()
        if existing:
            return existing
    item = models.HealthMeasurement(
        user_id=str(account.id), metric=payload.metric.strip(), value=payload.value,
        unit=payload.unit.strip(), observed_at=payload.observed_at,
        source=payload.source.strip(), source_record_id=payload.source_record_id,
        quality=payload.quality, metadata_json=payload.metadata_json
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/api/health-measurements", response_model=list[schemas.HealthMeasurementOut])
def list_health_measurements(metric: str | None = None, source: str | None = None, limit: int = 500, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    query = db.query(models.HealthMeasurement).filter(models.HealthMeasurement.user_id == str(account.id))
    if metric:
        query = query.filter(models.HealthMeasurement.metric == metric)
    if source:
        query = query.filter(models.HealthMeasurement.source == source)
    return query.order_by(models.HealthMeasurement.observed_at.desc()).limit(min(max(limit, 1), 2000)).all()


@app.get("/api/health-measurements/relationships")
def health_measurement_relationships(days: int = 90, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    from app.health_relationships import analyze_relationships
    account = _account_from_bearer(authorization, db)
    rows = db.query(models.HealthMeasurement).filter(
        models.HealthMeasurement.user_id == str(account.id)
    ).order_by(models.HealthMeasurement.observed_at.asc()).all()
    normalized = [{"date": row.observed_at.date().isoformat(), "metric": row.metric, "value": row.value,
                   "source": row.source, "unit": row.unit} for row in rows]
    return analyze_relationships(normalized, days=days)


@app.get("/api/insights/dashboard")
def health_insights_dashboard(days: int = 30, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Chart-ready account-scoped daily metric series and descriptive summary."""
    from datetime import timedelta
    account = _account_from_bearer(authorization, db)
    window = min(max(days, 7), 180)
    start = date.today() - timedelta(days=window - 1)
    rows = db.query(models.HealthMeasurement).filter(
        models.HealthMeasurement.user_id == str(account.id),
        models.HealthMeasurement.observed_at >= datetime.combine(start, datetime.min.time())
    ).order_by(models.HealthMeasurement.observed_at.asc()).all()
    grouped = {}
    for row in rows:
        day = row.observed_at.date().isoformat()
        key = (row.metric, row.unit)
        grouped.setdefault(key, {}).setdefault(day, []).append(float(row.value))
    series = []
    for (metric, unit), daily in sorted(grouped.items()):
        points = [{"date": day, "value": round(statistics.mean(values), 3), "samples": len(values)}
                  for day, values in sorted(daily.items())]
        vals = [p["value"] for p in points]
        series.append({"metric": metric, "unit": unit, "points": points,
                      "samples": len(points), "average": round(statistics.mean(vals), 3) if vals else None,
                      "latest": points[-1]["value"] if points else None,
                      "min": min(vals) if vals else None, "max": max(vals) if vals else None})
    checkins = db.query(DailyCheckInRecord).filter(
        DailyCheckInRecord.user_id == str(account.id),
        DailyCheckInRecord.checkin_date >= start
    ).order_by(DailyCheckInRecord.checkin_date.asc()).all()
    journal_series = []
    for metric, attr in [("energy", "energy"), ("mood", "mood"), ("stress", "stress"),
                         ("subjective_sleep", "subjective_sleep"), ("recovery", "recovery")]:
        points = [{"date": row.checkin_date.isoformat(), "value": float(getattr(row, attr))}
                  for row in checkins if getattr(row, attr) is not None]
        if points:
            journal_series.append({"metric": metric, "unit": "score_0_10", "points": points,
                                   "samples": len(points), "average": round(statistics.mean(p["value"] for p in points), 2),
                                   "latest": points[-1]["value"], "min": min(p["value"] for p in points),
                                   "max": max(p["value"] for p in points)})
    return {"window_days": window, "from": start.isoformat(), "to": date.today().isoformat(),
            "measurement_days": len({row.observed_at.date() for row in rows}),
            "journal_days": len({row.checkin_date for row in checkins}),
            "measurement_series": series, "journal_series": journal_series,
            "disclaimer": "Описательные личные данные и дневник. Не медицинские нормы, диагностика или доказательство причинно-следственной связи."}


@app.get("/api/reports/weekly-longevity")
def weekly_longevity_report(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Generate a concise weekly report from user's check-ins and normalized measurements."""
    from datetime import timedelta
    account = _account_from_bearer(authorization, db)
    uid = str(account.id)
    today = date.today()
    start = today - timedelta(days=6)
    previous_start = start - timedelta(days=7)
    checkins = db.query(DailyCheckInRecord).filter(
        DailyCheckInRecord.user_id == uid,
        DailyCheckInRecord.checkin_date >= previous_start,
        DailyCheckInRecord.checkin_date <= today
    ).order_by(DailyCheckInRecord.checkin_date.asc()).all()
    measures = db.query(models.HealthMeasurement).filter(
        models.HealthMeasurement.user_id == uid,
        models.HealthMeasurement.observed_at >= datetime.combine(previous_start, datetime.min.time())
    ).order_by(models.HealthMeasurement.observed_at.asc()).all()
    metrics = [("energy","Энергия","energy"),("mood","Настроение","mood"),
               ("stress","Стресс","stress"),("subjective_sleep","Качество сна","subjective_sleep"),
               ("recovery","Восстановление","recovery")]
    summaries=[]
    for key,label,attr in metrics:
        recent=[float(getattr(r,attr)) for r in checkins if r.checkin_date >= start and getattr(r,attr) is not None]
        prior=[float(getattr(r,attr)) for r in checkins if r.checkin_date < start and getattr(r,attr) is not None]
        ra=round(statistics.mean(recent),2) if recent else None
        pa=round(statistics.mean(prior),2) if prior else None
        summaries.append({"metric":key,"label":label,"current_week_average":ra,"previous_week_average":pa,
                          "change":round(ra-pa,2) if ra is not None and pa is not None else None,
                          "current_samples":len(recent),"previous_samples":len(prior)})
    by_metric={}
    for row in measures:
        by_metric.setdefault((row.metric,row.unit),[]).append(row)
    measurement_summary=[]
    for (metric,unit), rows in sorted(by_metric.items()):
        cur=[float(r.value) for r in rows if r.observed_at.date() >= start]
        prev=[float(r.value) for r in rows if previous_start <= r.observed_at.date() < start]
        if cur or prev:
            measurement_summary.append({"metric":metric,"unit":unit,
                "current_week_average":round(statistics.mean(cur),3) if cur else None,
                "previous_week_average":round(statistics.mean(prev),3) if prev else None,
                "current_samples":len(cur),"previous_samples":len(prev)})
    filled_days=len({r.checkin_date for r in checkins if r.checkin_date >= start})
    highlights=[]
    for item in summaries:
        if item["change"] is not None and abs(item["change"]) >= 1:
            direction="выросло" if item["change"]>0 else "снизилось"
            if item["metric"]=="stress": direction="вырос стресс" if item["change"]>0 else "снизился стресс"
            highlights.append({"type":"change","metric":item["metric"],"text":f'{item["label"]}: {direction} на {abs(item["change"])} балла относительно прошлой недели.'})
    if not highlights:
        highlights.append({"type":"coverage","text":"Нет достаточно выраженных изменений по заполненным показателям либо пока недостаточно сравнительных данных."})
    return {"period":{"from":start.isoformat(),"to":today.isoformat()},
            "checkin_days":filled_days,"checkin_comparison":summaries,
            "measurement_comparison":measurement_summary,"highlights":highlights,
            "suggested_review_questions":["Что помогало сохранять энергию на этой неделе?","Были ли дни с необычной нагрузкой, поездками или недосыпом?","Какой один небольшой шаг стоит попробовать на следующей неделе?"],
            "disclaimer":"Недельный описательный обзор личных записей, не диагноз, медицинская рекомендация или вывод о причинности. Отсутствие данных не означает отсутствие события."}


class LongevityCoachRequest(_BaseModel):
    question: str = _Field(min_length=3, max_length=2000)
    locale: str = "ru"

def _coach_context(account_id: str, db: Session):
    from datetime import timedelta
    today = date.today()
    start = today - timedelta(days=27)
    checkins = db.query(DailyCheckInRecord).filter(
        DailyCheckInRecord.user_id == account_id,
        DailyCheckInRecord.checkin_date >= start
    ).order_by(DailyCheckInRecord.checkin_date.asc()).all()
    measures = db.query(models.HealthMeasurement).filter(
        models.HealthMeasurement.user_id == account_id,
        models.HealthMeasurement.observed_at >= datetime.combine(start, datetime.min.time())
    ).order_by(models.HealthMeasurement.observed_at.asc()).limit(500).all()
    checkin_data = [{"date":r.checkin_date.isoformat(),"energy":r.energy,"mood":r.mood,
                     "stress":r.stress,"subjective_sleep":r.subjective_sleep,"recovery":r.recovery}
                    for r in checkins]
    measurement_data = [{"date":r.observed_at.date().isoformat(),"metric":r.metric,"value":r.value,
                          "unit":r.unit,"source":r.source} for r in measures]
    nutrition = db.query(NutritionDiaryRecord).filter(
        NutritionDiaryRecord.user_id == account_id,
        NutritionDiaryRecord.entry_date >= start,
        NutritionDiaryRecord.entry_date <= today
    ).order_by(NutritionDiaryRecord.entry_date.asc()).all()
    goals = db.query(GoalRecord).filter(GoalRecord.user_id == account_id, GoalRecord.status == "active").all()
    profile = db.query(NutritionProfileRecord).filter(NutritionProfileRecord.user_id == account_id).first()
    events = db.query(LifeCalendarRecord).filter(
        LifeCalendarRecord.user_id == account_id,
        LifeCalendarRecord.event_date >= start,
        LifeCalendarRecord.event_date <= today
    ).order_by(LifeCalendarRecord.event_date.asc()).limit(100).all()
    nutrition_data = [{"date":r.entry_date.isoformat(),"meal":r.meal_type,"food":r.food_name,
        "portion_g":r.portion_g,"kcal":r.calories,"protein_g":r.protein_g,"fat_g":r.fat_g,
        "carbs_g":r.carbs_g,"source":r.source,"notes":r.notes} for r in nutrition]
    event_data = [{"date":r.event_date.isoformat(),"title":r.title,"category":r.category,
        "details":r.details,"impact_rating":r.impact_rating} for r in events]
    goal_data = [{"type":g.goal_type,"target":g.target_value,"unit":g.unit,
        "target_date":g.target_date.isoformat() if g.target_date else None,"notes":g.notes} for g in goals]
    nutrition_targets = None if not profile else {"daily_calorie_target":profile.daily_calorie_target,
        "protein_g":profile.protein_g,"fat_g":profile.fat_g,"carbs_g":profile.carbs_g,
        "preferred_cuisines":profile.preferred_cuisines,"meals_per_day":profile.meals_per_day,
        "notes":profile.notes}
    return {"period":{"from":start.isoformat(),"to":today.isoformat()},
            "checkins":checkin_data,"measurements":measurement_data,
            "nutrition_diary":nutrition_data,"active_goals":goal_data,
            "nutrition_profile":nutrition_targets,"life_events":event_data,
            "coverage":{"checkin_days":len({r.checkin_date for r in checkins}),
                        "measurement_count":len(measures),"nutrition_entries":len(nutrition),
                        "life_events":len(events),"active_goals":len(goals),
                        "nutrition_profile_available":profile is not None}}

@app.post("/api/coach/ask")
def personal_longevity_coach(payload: LongevityCoachRequest, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account = _account_from_bearer(authorization, db)
    cfg = _ai_gateway_config()
    if not cfg["base_url"] or not cfg["api_key"] or not cfg["model"]:
        raise HTTPException(status_code=503, detail={"code":"AI_GATEWAY_NOT_CONFIGURED","message":"Настрой AI Gateway на сервере: VIRELLIA_AI_BASE_URL, VIRELLIA_AI_API_KEY, VIRELLIA_AI_MODEL."})
    context = _coach_context(str(account.id), db)
    system = (
        "You are Virellia, a cautious personal longevity and wellbeing assistant. "
        "Use only the supplied user data to make claims about this user. If data is sparse, say so. "
        "Consider check-ins, measurements, food diary, nutrition targets, active goals and life events together; do not assume missing logs mean the activity did not happen. "
        "Do not diagnose, prescribe, estimate lifespan, claim causal relationships, or recommend changing prescribed medication. "
        "Give practical low-risk habit suggestions, distinguish observations from hypotheses, mention when clinician input is appropriate, "
        "and remind the user that wearable values and self-reports can be noisy. Return JSON only: "
        "{answer:string, caveats:string[], data_coverage:object}. "
        "User language: "+payload.locale
    )
    body={"model":cfg["model"],"messages":[
        {"role":"system","content":system},
        {"role":"user","content":"User question: "+payload.question+"\nPersonal data context JSON: "+_json.dumps(context,ensure_ascii=False)}
    ],"temperature":0.2}
    req=urllib.request.Request(cfg["base_url"]+"/chat/completions",data=_json.dumps(body).encode(),
        headers={"Authorization":"Bearer "+cfg["api_key"],"Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=45) as response: result=_json.loads(response.read().decode())
        content=result["choices"][0]["message"]["content"]
        parsed=_json.loads(content[content.find("{"):content.rfind("}")+1])
        answer=str(parsed.get("answer","")).strip()
        if not answer: raise ValueError("empty answer")
        return {"answer":answer,"caveats":parsed.get("caveats",[]),
                "data_coverage":context["coverage"],"period":context["period"],
                "provider":cfg["provider"],"model":cfg["model"],
                "disclaimer":"Информационная поддержка, не диагностика или медицинское назначение."}
    except Exception as exc:
        raise HTTPException(status_code=502,detail={"code":"AI_COACH_FAILED","message":"AI provider response failed or did not return valid JSON.","reason":str(exc)[:180]})


class WeeklyCoachPlanRequest(_BaseModel):
    locale: str = "ru"
    days: int = _Field(default=7, ge=3, le=7)

@app.post("/api/coach/weekly-plan")
def create_ai_weekly_plan(payload: WeeklyCoachPlanRequest, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Generate and persist a personalized, low-risk habit plan using the user's 28-day context."""
    account = _account_from_bearer(authorization, db)
    cfg = _ai_gateway_config()
    if not cfg["base_url"] or not cfg["api_key"] or not cfg["model"]:
        raise HTTPException(status_code=503, detail={"code":"AI_GATEWAY_NOT_CONFIGURED","message":"AI Gateway не настроен."})
    context = _coach_context(str(account.id), db)
    system = (
        "You are Virellia, a cautious personal wellbeing coach. Create a practical short plan based only on the supplied data. "
        "Do not diagnose, prescribe, estimate lifespan, claim causality, or suggest medication changes. "
        "Do not treat missing logs as evidence of inactivity. Make actions small, safe, specific, flexible and achievable; "
        "avoid aggressive calorie restriction or training increases. If data are sparse, make a general gentle plan and say so. "
        "Return JSON only with {title:string, summary:string, actions:[{title:string,description:string,category:string,priority:1|2|3,day_offset:integer}], caveats:[string]}. "
        "Provide 3 to 6 actions across the requested period, no more than one action per day, in the user's language: " + payload.locale
    )
    body={"model":cfg["model"],"messages":[{"role":"system","content":system},{"role":"user","content":"Create a " + str(payload.days) + " day plan. Personal context JSON: " + _json.dumps(context,ensure_ascii=False)}],"temperature":0.25}
    req=urllib.request.Request(cfg["base_url"]+"/chat/completions",data=_json.dumps(body).encode(),headers={"Authorization":"Bearer "+cfg["api_key"],"Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=45) as response: result=_json.loads(response.read().decode())
        content=result["choices"][0]["message"]["content"]
        parsed=_json.loads(content[content.find("{"):content.rfind("}")+1])
        actions=parsed.get("actions",[])
        if not isinstance(actions,list) or not 3 <= len(actions) <= 6: raise ValueError("actions must contain 3 to 6 items")
        start=date.today()
        saved=[]
        for item in actions:
            offset=max(0,min(payload.days-1,int(item.get("day_offset",0))))
            record=ActionPlanRecord(user_id=str(account.id),plan_date=start+timedelta(days=offset),
                title=str(item.get("title","Практический шаг"))[:180],description=str(item.get("description",""))[:2000],
                category=str(item.get("category","wellbeing"))[:40],priority=max(1,min(3,int(item.get("priority",2)))),
                status="planned",source="ai_coach")
            db.add(record); saved.append(record)
        db.commit()
        for record in saved: db.refresh(record)
        return {"title":str(parsed.get("title","План на неделю")),"summary":str(parsed.get("summary","")),
                "actions":[{"id":r.id,"date":r.plan_date.isoformat(),"title":r.title,"description":r.description,
                "category":r.category,"priority":r.priority,"status":r.status} for r in saved],
                "caveats":parsed.get("caveats",[]),"data_coverage":context["coverage"],
                "provider":cfg["provider"],"model":cfg["model"],
                "disclaimer":"План привычек и самонаблюдения, не медицинское назначение. Можно пропускать или адаптировать шаги."}
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=502,detail={"code":"AI_WEEKLY_PLAN_FAILED","message":"AI не вернул корректный план.","reason":str(exc)[:180]})

@app.patch("/api/longevity/action-plan/{item_id}/status")
def update_action_plan_status(item_id: int, payload: dict, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    account=_account_from_bearer(authorization,db)
    status=str(payload.get("status",""))
    if status not in {"planned","completed","skipped"}:
        raise HTTPException(status_code=422,detail="status must be planned, completed, or skipped")
    record=db.query(ActionPlanRecord).filter(ActionPlanRecord.id==item_id,ActionPlanRecord.user_id==str(account.id)).first()
    if not record: raise HTTPException(status_code=404,detail="Action plan item not found")
    record.status=status; db.commit(); db.refresh(record); return record


class WeeklyPlanReviewRequest(_BaseModel):
    locale: str = "ru"
    days: int = _Field(default=7, ge=3, le=14)

@app.post("/api/coach/plan-review")
def review_ai_action_plan(payload: WeeklyPlanReviewRequest, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Review recent habit-plan completion and personal wellbeing context; suggest gentle adjustments."""
    account = _account_from_bearer(authorization, db)
    cfg = _ai_gateway_config()
    if not cfg["base_url"] or not cfg["api_key"] or not cfg["model"]:
        raise HTTPException(status_code=503, detail={"code":"AI_GATEWAY_NOT_CONFIGURED","message":"AI Gateway не настроен."})
    start = date.today() - timedelta(days=payload.days - 1)
    records = db.query(ActionPlanRecord).filter(
        ActionPlanRecord.user_id == str(account.id),
        ActionPlanRecord.plan_date >= start,
        ActionPlanRecord.plan_date <= date.today()
    ).order_by(ActionPlanRecord.plan_date.asc()).all()
    counts = {"planned":0,"completed":0,"skipped":0}
    items = []
    for r in records:
        status = r.status if r.status in counts else "planned"
        counts[status] += 1
        items.append({"date":r.plan_date.isoformat(),"title":r.title,"description":r.description,
                      "category":r.category,"priority":r.priority,"status":status})
    context = _coach_context(str(account.id), db)
    review_context = {"period_days":payload.days,"plan_items":items,"status_counts":counts,
                      "completion_rate":round(counts["completed"]/len(items),2) if items else None,
                      "health_context":context}
    system = (
        "You are Virellia, a cautious personal wellbeing coach. Review plan adherence and supplied wellbeing context. "
        "Be supportive and non-judgmental; incomplete tasks are not failure and missing data is not proof of inactivity. "
        "Suggest gentle adjustment, prioritization and realistic next steps. Never diagnose, prescribe, estimate lifespan, "
        "claim causality, change medicines, or recommend aggressive diet/training. Return JSON only: "
        "{summary:string, wins:[string], barriers_or_patterns:[string], next_week_adjustments:[string], "
        "suggested_focus:string, caveats:[string]}. Respond in user's language: "+payload.locale
    )
    body={"model":cfg["model"],"messages":[{"role":"system","content":system},
          {"role":"user","content":"Review my recent action plan. Context JSON: "+_json.dumps(review_context,ensure_ascii=False)}],
          "temperature":0.2}
    req=urllib.request.Request(cfg["base_url"]+"/chat/completions",data=_json.dumps(body).encode(),
        headers={"Authorization":"Bearer "+cfg["api_key"],"Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=45) as response: result=_json.loads(response.read().decode())
        content=result["choices"][0]["message"]["content"]
        parsed=_json.loads(content[content.find("{"):content.rfind("}")+1])
        if not str(parsed.get("summary","")).strip(): raise ValueError("empty summary")
        return {"review":parsed,"plan_stats":counts,"completion_rate":review_context["completion_rate"],
                "period_days":payload.days,"data_coverage":context["coverage"],"provider":cfg["provider"],
                "model":cfg["model"],"disclaimer":"Поддержка привычек и самонаблюдения, не медицинское назначение. План можно адаптировать."}
    except Exception as exc:
        raise HTTPException(status_code=502,detail={"code":"AI_PLAN_REVIEW_FAILED","message":"AI не вернул корректный разбор плана.","reason":str(exc)[:180]})


@app.get("/api/longevity/progress-score")
def longevity_progress_score(days: int = 28, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Explainable personal progress index from available user check-ins, measurements and plan logs."""
    from datetime import timedelta
    from .longevity_progress_score import build_progress_score
    account=_account_from_bearer(authorization,db)
    window=min(max(days,7),180); start=date.today()-timedelta(days=window-1); uid=str(account.id)
    observations={}
    checkins=db.query(DailyCheckInRecord).filter(DailyCheckInRecord.user_id==uid,DailyCheckInRecord.checkin_date>=start).all()
    for metric in ["energy","mood","stress","subjective_sleep","recovery"]:
        observations[metric]=[getattr(r,metric) for r in checkins if getattr(r,metric) is not None]
    measures=db.query(models.HealthMeasurement).filter(models.HealthMeasurement.user_id==uid,
        models.HealthMeasurement.observed_at>=datetime.combine(start,datetime.min.time())).all()
    for r in measures:
        key=r.metric.strip().lower().replace(" ","_")
        observations.setdefault(key,[]).append(r.value)
    plan=db.query(ActionPlanRecord).filter(ActionPlanRecord.user_id==uid,ActionPlanRecord.plan_date>=start,
        ActionPlanRecord.plan_date<=date.today()).all()
    counts={"total":len(plan),"completed":sum(1 for r in plan if r.status=="completed")}
    result=build_progress_score(observations,counts)
    result.update({"window_days":window,"from":start.isoformat(),"to":date.today().isoformat(),
                   "checkin_days":len({r.checkin_date for r in checkins}),"measurement_count":len(measures),
                   "action_plan_items":counts["total"],"disclaimer":"Не медицинская оценка и не прогноз долголетия."})
    return result


@app.get("/api/longevity/adaptive-baseline")
def longevity_adaptive_baseline(recent_days: int = 14, baseline_days: int = 28,
                                authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Compare recent user health observations with their preceding personal baseline."""
    from datetime import timedelta
    from .longevity_adaptive_baseline import compare_personal_baseline
    account=_account_from_bearer(authorization,db)
    recent=max(7,min(int(recent_days),30)); baseline=max(14,min(int(baseline_days),90))
    end=date.today(); start=end-timedelta(days=recent+baseline-1); uid=str(account.id)
    observations={}
    checkins=db.query(DailyCheckInRecord).filter(
        DailyCheckInRecord.user_id==uid,DailyCheckInRecord.checkin_date>=start,
        DailyCheckInRecord.checkin_date<=end).all()
    for metric in ["energy","mood","stress","subjective_sleep","recovery"]:
        observations[metric]=[{"date":r.checkin_date.isoformat(),"value":getattr(r,metric),"unit":"0–10"}
                              for r in checkins if getattr(r,metric) is not None]
    measures=db.query(models.HealthMeasurement).filter(
        models.HealthMeasurement.user_id==uid,
        models.HealthMeasurement.observed_at>=datetime.combine(start,datetime.min.time()),
        models.HealthMeasurement.observed_at<=datetime.combine(end,datetime.max.time())).all()
    for r in measures:
        key=r.metric.strip().lower().replace(" ","_")
        observations.setdefault(key,[]).append({"date":r.observed_at.date().isoformat(),
                                               "value":r.value,"unit":r.unit})
    result=compare_personal_baseline(observations,recent,baseline)
    result.update({"from":start.isoformat(),"to":end.isoformat(),
                   "checkin_days":len({r.checkin_date for r in checkins}),
                   "measurement_count":len(measures)})
    return result
