from app.longevity_adaptive_baseline import compare_personal_baseline

def test_personal_baseline_detects_higher_energy():
    rows=[{"date":f"2026-10-{d:02d}","value":4} for d in range(1,29)]
    rows += [{"date":f"2026-11-{d:02d}","value":7} for d in range(1,15)]
    result=compare_personal_baseline({"energy":rows},recent_days=14,baseline_days=28)
    assert result["metrics"]["energy"]["trend"]=="improved"
    assert result["metrics"]["energy"]["absolute_change"]==3

def test_unknown_metric_is_descriptive_not_good_bad():
    rows=[{"date":f"2026-10-{d:02d}","value":50} for d in range(1,29)]
    rows += [{"date":f"2026-11-{d:02d}","value":60} for d in range(1,15)]
    result=compare_personal_baseline({"weight":rows},recent_days=14,baseline_days=28)
    assert result["metrics"]["weight"]["trend"]=="changed"

def test_insufficient_data_is_not_scored():
    result=compare_personal_baseline({"energy":[{"date":"2026-11-01","value":5}]})
    assert result["metrics"]["energy"]["trend"]=="insufficient_data"
