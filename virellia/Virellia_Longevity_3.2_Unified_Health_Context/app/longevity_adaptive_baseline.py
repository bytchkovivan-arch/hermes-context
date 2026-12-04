"""Personal-baseline comparison for Virellia. Descriptive only; not a clinical score."""
from statistics import mean

# Only directional interpretations that are generally meaningful for a self-tracked trend.
# This intentionally does NOT assign "good/bad" to weight, calories, HRV, or unknown metrics.
DIRECTION = {
    "energy": "higher", "mood": "higher", "recovery": "higher",
    "subjective_sleep": "higher", "sleep_hours": "higher",
    "sleep_duration_minutes": "higher", "steps": "higher",
    "active_minutes": "higher", "training_minutes": "higher",
    "strength_sessions": "higher", "stress": "lower",
}
LABELS = {
    "energy":"Энергия", "mood":"Настроение", "recovery":"Восстановление",
    "subjective_sleep":"Субъективный сон", "sleep_hours":"Продолжительность сна",
    "sleep_duration_minutes":"Сон", "steps":"Шаги", "active_minutes":"Активные минуты",
    "training_minutes":"Минуты тренировок", "strength_sessions":"Силовые тренировки",
    "stress":"Стресс", "hrv":"HRV", "resting_heart_rate":"Пульс покоя",
    "weight":"Вес", "protein_g":"Белок", "calories":"Калории",
}

def compare_personal_baseline(observations, recent_days=14, baseline_days=28, minimum_samples=3):
    """observations: metric -> iterable of {'date': ISO date, 'value': number, 'unit': optional}."""
    metrics = {}
    for key, items in (observations or {}).items():
        clean=[]
        for item in items or []:
            try:
                val=float(item.get("value"))
                day=str(item.get("date",""))[:10]
                if day and val == val and abs(val) != float("inf"):
                    clean.append({"date":day,"value":val,"unit":item.get("unit")})
            except (TypeError, ValueError, AttributeError):
                continue
        clean.sort(key=lambda x:x["date"])
        if not clean: continue
        # Date-window split is relative to the latest observation date, so historical data works too.
        from datetime import date, timedelta
        try: end=date.fromisoformat(clean[-1]["date"])
        except ValueError: continue
        recent_start=end-timedelta(days=max(1,int(recent_days))-1)
        baseline_end=recent_start-timedelta(days=1)
        baseline_start=baseline_end-timedelta(days=max(1,int(baseline_days))-1)
        recent=[x["value"] for x in clean if recent_start.isoformat()<=x["date"]<=end.isoformat()]
        baseline=[x["value"] for x in clean if baseline_start.isoformat()<=x["date"]<=baseline_end.isoformat()]
        item={"label":LABELS.get(key,key.replace("_"," ").title()),
              "recent_mean":round(mean(recent),2) if recent else None,
              "baseline_mean":round(mean(baseline),2) if baseline else None,
              "recent_samples":len(recent),"baseline_samples":len(baseline),
              "unit":next((x["unit"] for x in reversed(clean) if x.get("unit")),None),
              "direction":DIRECTION.get(key,"descriptive")}
        if len(recent)>=minimum_samples and len(baseline)>=minimum_samples:
            delta=mean(recent)-mean(baseline)
            pct=(delta/abs(mean(baseline))*100) if mean(baseline)!=0 else None
            item["absolute_change"]=round(delta,2)
            item["percent_change"]=round(pct,1) if pct is not None else None
            if abs(delta)<0.000001: trend="stable"
            elif key in DIRECTION and ((delta>0 and DIRECTION[key]=="higher") or (delta<0 and DIRECTION[key]=="lower")): trend="improved"
            elif key in DIRECTION: trend="declined"
            else: trend="changed"
            item["trend"]=trend
        else:
            item["absolute_change"]=None; item["percent_change"]=None
            item["trend"]="insufficient_data"
        metrics[key]=item
    return {
        "title":"Personal baseline comparison",
        "recent_days":max(1,int(recent_days)),
        "baseline_days":max(1,int(baseline_days)),
        "metrics":metrics,
        "coverage":{"metrics_with_data":len(metrics),
                    "metrics_comparable":sum(1 for x in metrics.values() if x["trend"] not in ("insufficient_data",))},
        "method":"Recent period compared with the immediately preceding personal period. Metric means; minimum 3 observations per window.",
        "disclaimer":"Описательная динамика личных записей, не медицинская оценка. Улучшение не означает причинно доказанный эффект; направление для неизвестных показателей не интерпретируется."
    }
