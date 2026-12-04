"""Virellia 2.6 Garmin metric normalization and descriptive health intelligence.

This module deliberately accepts normalized records from a Garmin adapter/import layer.
It does not scrape Garmin or claim a live Garmin connection. Raw provider integration
must be implemented against a currently authorized API/export route.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta
from statistics import mean, median, pstdev
from typing import Any


METRIC_DEFINITIONS = {
    "resting_hr": {"label": "Пульс покоя", "unit": "bpm", "direction": "lower_usually_better"},
    "hrv_ms": {"label": "HRV", "unit": "ms", "direction": "personal_range"},
    "sleep_minutes": {"label": "Продолжительность сна", "unit": "min", "direction": "personal_range"},
    "steps": {"label": "Шаги", "unit": "steps", "direction": "goal_or_baseline"},
    "active_minutes": {"label": "Активные минуты", "unit": "min", "direction": "goal_or_baseline"},
    "training_load": {"label": "Тренировочная нагрузка", "unit": "provider_units", "direction": "personal_range"},
    "body_weight_kg": {"label": "Вес", "unit": "kg", "direction": "goal_or_trend"},
    "sleep_score": {"label": "Оценка сна Garmin", "unit": "provider_score", "direction": "personal_range"},
    "stress_score": {"label": "Оценка стресса Garmin", "unit": "provider_score", "direction": "personal_range"},
}


def summarize_metric(records: list[dict[str, Any]], metric: str, days: int = 28, today: date | None = None) -> dict[str, Any]:
    """Summarize one metric by date; baseline is descriptive and needs 14 daily samples."""
    today = today or date.today()
    days = max(7, min(int(days), 90))
    start = today - timedelta(days=days - 1)
    daily: dict[date, list[float]] = defaultdict(list)
    for row in records:
        try:
            raw_date = row.get("date")
            day = raw_date if isinstance(raw_date, date) else date.fromisoformat(str(raw_date)[:10])
            value = row.get("value")
            if start <= day <= today and value is not None:
                value = float(value)
                if value == value and abs(value) != float("inf"):
                    daily[day].append(value)
        except (ValueError, TypeError):
            continue
    values = [mean(day_values) for _, day_values in sorted(daily.items())]
    definition = METRIC_DEFINITIONS.get(metric, {"label": metric, "unit": "unknown", "direction": "personal_range"})
    med = median(values) if values else None
    latest = values[-1] if values else None
    return {
        "metric": metric, **definition, "window_days": days, "daily_samples": len(values),
        "mean": round(mean(values), 2) if values else None,
        "median": round(med, 2) if med is not None else None,
        "sd": round(pstdev(values), 2) if len(values) >= 2 else None,
        "latest": round(latest, 2) if latest is not None else None,
        "delta_from_median": round(latest - med, 2) if latest is not None and med is not None else None,
        "baseline_ready": len(values) >= 14,
        "data_quality": "daily_aggregated" if values else "no_data",
        "interpretation": "Descriptive personal trend only; not a clinical reference range."
    }


def summarize_all(records: list[dict[str, Any]], days: int = 28, today: date | None = None) -> dict[str, Any]:
    metrics = sorted({str(r.get("metric")) for r in records if r.get("metric")})
    return {
        "window_days": max(7, min(int(days), 90)),
        "metrics": [summarize_metric([r for r in records if r.get("metric") == m], m, days, today) for m in metrics],
        "limitations": [
            "This module consumes normalized records; it does not fetch Garmin data itself.",
            "A provider/API/export adapter and consent flow are still required for real imports.",
            "Daily baseline requires at least 14 daily values and is descriptive, not diagnostic.",
            "HRV, sleep score, stress and training-load scales are device/provider dependent."
        ]
    }
