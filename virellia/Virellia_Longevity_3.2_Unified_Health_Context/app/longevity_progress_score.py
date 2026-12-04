"""Transparent, non-diagnostic personal progress score for Virellia."""
from statistics import mean

DOMAINS = {
    "wellbeing": ["energy", "mood", "stress", "subjective_sleep", "recovery"],
    "movement": ["steps", "active_minutes", "training_minutes", "strength_sessions"],
    "sleep": ["sleep_hours", "sleep_duration_minutes", "subjective_sleep"],
    "nutrition": ["protein_g", "calories", "nutrition_logged"],
    "habit_adherence": ["action_plan_completion", "habit_completion"],
}

def _scale(value, metric):
    try: v=float(value)
    except (TypeError, ValueError): return None
    if metric == "stress":
        return max(0,min(100,100-v*10)) if 0 <= v <= 10 else None
    if metric in {"subjective_sleep","energy","mood","recovery"}:
        return max(0,min(100,v*10)) if 0 <= v <= 10 else None
    if metric in {"sleep_hours"}:
        return max(0,min(100,v/8*100))
    if metric in {"sleep_duration_minutes"}:
        return max(0,min(100,v/480*100))
    if metric in {"steps"}:
        return max(0,min(100,v/8000*100))
    if metric in {"active_minutes","training_minutes"}:
        return max(0,min(100,v/150*100))
    if metric == "strength_sessions":
        return max(0,min(100,v/2*100))
    if metric == "protein_g":
        return max(0,min(100,v/100*100))
    if metric in {"action_plan_completion","habit_completion","nutrition_logged"}:
        return max(0,min(100,v*100 if v <= 1 else v))
    if metric == "calories":
        return None  # no personal target / safe direction available
    return None

def build_progress_score(observations, action_plan_counts=None):
    """observations: metric -> list of values; returns domain scores and data coverage."""
    action_plan_counts=action_plan_counts or {}
    obs={k:list(v) for k,v in observations.items() if isinstance(v,(list,tuple))}
    if action_plan_counts.get("total",0):
        obs["action_plan_completion"]=[100*action_plan_counts.get("completed",0)/action_plan_counts["total"]]
    domain_scores={}
    domain_coverage={}
    for domain, metrics in DOMAINS.items():
        scores=[]
        used=[]
        for metric in metrics:
            vals=obs.get(metric,[])
            valid=[_scale(x,metric) for x in vals]
            valid=[x for x in valid if x is not None]
            if valid:
                scores.append(mean(valid)); used.append(metric)
        domain_scores[domain]=round(mean(scores),1) if scores else None
        domain_coverage[domain]={"available_metrics":used,"metric_count":len(used),"possible_metrics":len(metrics)}
    available=[v for v in domain_scores.values() if v is not None]
    score=round(mean(available),1) if available else None
    return {"score":score,"label":"Personal Progress Index","domains":domain_scores,
            "coverage":domain_coverage,"available_domains":len(available),"total_domains":len(DOMAINS),
            "method":"Mean of available metric scores, then mean of available domains; no missing-data penalty.",
            "caveats":["Exploratory personal progress indicator, not a medical score or health diagnosis.",
                        "Reference values are simple configurable display scales, not clinical targets.",
                        "Calories are excluded until a user's safe personal target is available.",
                        "Missing data is not treated as a negative result."]}
