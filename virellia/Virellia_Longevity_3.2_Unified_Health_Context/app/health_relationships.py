"""Virellia 2.7 Smart Health Journal: exploratory within-person associations.

Inputs are normalized daily observations. Output is descriptive/exploratory only;
it does not establish causality or provide clinical diagnoses.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from math import sqrt
from statistics import mean
from typing import Any

METRIC_LABELS = {
    "sleep_minutes": "Продолжительность сна",
    "hrv_ms": "HRV",
    "resting_hr": "Пульс покоя",
    "training_load": "Тренировочная нагрузка",
    "steps": "Шаги",
    "active_minutes": "Активные минуты",
    "energy": "Энергия",
    "mood": "Настроение",
    "stress": "Стресс",
    "recovery": "Восстановление",
    "protein_g": "Белок",
    "calories": "Калорийность",
    "alcohol_units": "Алкоголь (единицы журнала)",
    "water_ml": "Вода",
    "body_weight_kg": "Вес",
}

# Pairing selected previous-day exposures to next-day outcomes is useful for
# exploratory lag analysis, but the result remains observational.
LAGGED_PAIRS = [
    ("sleep_minutes", "energy", 0, "Сон ↔ энергия в тот же день"),
    ("sleep_minutes", "energy", 1, "Сон предыдущего дня ↔ энергия следующего дня"),
    ("training_load", "recovery", 1, "Нагрузка предыдущего дня ↔ восстановление следующего дня"),
    ("training_load", "resting_hr", 1, "Нагрузка предыдущего дня ↔ пульс покоя следующего дня"),
    ("stress", "subjective_sleep", 0, "Стресс ↔ субъективное качество сна"),
    ("protein_g", "recovery", 0, "Белок ↔ восстановление"),
    ("calories", "energy", 0, "Калорийность ↔ энергия"),
    ("steps", "mood", 0, "Шаги ↔ настроение"),
    ("alcohol_units", "subjective_sleep", 1, "Алкоголь предыдущего дня ↔ качество сна следующего дня"),
]

def _pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 5:
        return None
    mx, my = mean(xs), mean(ys)
    dx, dy = [x - mx for x in xs], [y - my for y in ys]
    denom = sqrt(sum(x*x for x in dx) * sum(y*y for y in dy))
    if denom == 0:
        return None
    return sum(a*b for a, b in zip(dx, dy)) / denom


def analyze_relationships(records: list[dict[str, Any]], days: int = 90, today: date | None = None) -> dict[str, Any]:
    today = today or date.today()
    days = max(14, min(int(days), 365))
    start = today - timedelta(days=days - 1)
    daily: dict[str, dict[date, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in records:
        try:
            metric = str(row.get("metric"))
            raw_day = row.get("date")
            day = raw_day if isinstance(raw_day, date) else date.fromisoformat(str(raw_day)[:10])
            value = row.get("value")
            if metric and value is not None and start <= day <= today:
                val = float(value)
                if val == val and abs(val) != float("inf"):
                    daily[metric][day].append(val)
        except (ValueError, TypeError):
            continue
    aggregated = {m: {d: mean(vals) for d, vals in days_map.items()} for m, days_map in daily.items()}
    findings = []
    for x_metric, y_metric, lag, label in LAGGED_PAIRS:
        xmap, ymap = aggregated.get(x_metric, {}), aggregated.get(y_metric, {})
        xs, ys = [], []
        for day in sorted(ymap):
            exposure_day = day - timedelta(days=lag)
            if exposure_day in xmap:
                xs.append(xmap[exposure_day])
                ys.append(ymap[day])
        r = _pearson(xs, ys)
        findings.append({
            "label": label,
            "exposure_metric": x_metric,
            "outcome_metric": y_metric,
            "lag_days": lag,
            "paired_days": len(xs),
            "correlation_r": round(r, 3) if r is not None else None,
            "status": "exploratory_result" if r is not None else "insufficient_or_constant_data",
            "explanation": "Совместная динамика не доказывает причинность; возможны пропуски и смешивающие факторы."
        })
    available = sorted(aggregated.keys())
    return {
        "window_days": days,
        "from": start.isoformat(),
        "to": today.isoformat(),
        "available_metrics": available,
        "relationships": findings,
        "minimum_pairs": 5,
        "disclaimer": "Исследовательские внутрипользовательские связи, не диагноз и не причинно-следственный вывод. Не использовать как основание для отмены лечения или изменения назначений."
    }
