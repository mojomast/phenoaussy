from phenoa.engine import PhenoaEngine, seasonal_report
from phenoa.models import CueObservation, SeasonalTask, ThermalSignal

def test_watch_without_cue():
    task=SeasonalTask("Book AC", "hvac", "first-80f-night", lead_time_days=14)
    rec=PhenoaEngine("2026-04-01").evaluate_task(task, [], [])
    assert rec.window.status == "watch"
    assert "waiting" in rec.window.rationale

def test_prepare_before_peak():
    task=SeasonalTask("Book AC", "hvac", "first-80f-night", lead_time_days=21, cues=["first-80f-night"])
    cue=CueObservation("2026-05-01", "first-80f-night")
    rec=PhenoaEngine("2026-04-15").evaluate_task(task, [cue], [])
    assert rec.window.status == "prepare"
    assert rec.window.start_date == "2026-04-10"

def test_act_during_window():
    task=SeasonalTask("Drain mosquito water", "pests", "first-mosquito", cues=["first-mosquito"], duration_days=30)
    cue=CueObservation("2026-04-10", "first-mosquito")
    rec=PhenoaEngine("2026-04-20").evaluate_task(task, [cue], [])
    assert rec.window.status == "act"

def test_wind_down_after_peak():
    task=SeasonalTask("Wash winter gear", "storage", "leaf-out", cues=["leaf-out"], duration_days=10)
    cue=CueObservation("2026-04-01", "leaf-out")
    rec=PhenoaEngine("2026-04-15").evaluate_task(task, [cue], [])
    assert rec.window.status == "wind-down"

def test_recover_after_missed_window():
    task=SeasonalTask("Start allergy meds", "pollen", "tree-pollen", cues=["tree-pollen"], duration_days=7, missed_window_recovery="use mitigation plan")
    cue=CueObservation("2026-03-01", "tree-pollen")
    rec=PhenoaEngine("2026-04-01").evaluate_task(task, [cue], [])
    assert rec.window.status == "recover"
    assert rec.window.recovery == "use mitigation plan"

def test_false_spring_sensitive_stages_not_act():
    task=SeasonalTask("Plant tomatoes", "garden", "early-bud", false_spring_sensitive=True, cues=["early-bud"], threshold=100)
    cues=[CueObservation("2026-03-15", "early-bud"), CueObservation("2026-03-20", "frost-warning")]
    rec=PhenoaEngine("2026-03-22").evaluate_task(task, cues, [ThermalSignal("2026-03-22", "gdd", 130)])
    assert rec.window.status == "prepare"
    assert rec.false_spring_risk is True
    assert "delay" in rec.window.rationale

def test_frost_clear_allows_act():
    task=SeasonalTask("Plant tomatoes", "garden", "early-bud", false_spring_sensitive=True, cues=["early-bud"], duration_days=20)
    cues=[CueObservation("2026-04-01", "early-bud"), CueObservation("2026-04-02", "frost-clear")]
    rec=PhenoaEngine("2026-04-05").evaluate_task(task, cues, [])
    assert rec.window.status == "act"
    assert rec.false_spring_risk is False

def test_thermal_threshold_opens_window():
    task=SeasonalTask("Book AC", "hvac", "heat-load", lead_time_days=10, threshold=200)
    rec=PhenoaEngine("2026-05-10").evaluate_task(task, [], [ThermalSignal("2026-05-10", "gdd", 250)])
    assert rec.window.status in {"prepare", "act"}
    assert rec.thermal_value == 250

def test_report_mentions_status_and_rationale():
    task=SeasonalTask("Mosquito prep", "pests", "first-mosquito", cues=["first-mosquito"])
    recs=PhenoaEngine("2026-04-12").recommend([task], [CueObservation("2026-04-10", "first-mosquito")], [])
    text=seasonal_report(recs)
    assert "Mosquito prep" in text
    assert "Cue basis" in text

def test_recommend_sorts_by_status():
    tasks=[SeasonalTask("B", "x", "missing"), SeasonalTask("A", "x", "cue", cues=["cue"])]
    recs=PhenoaEngine("2026-04-02").recommend(tasks, [CueObservation("2026-04-01", "cue")], [])
    assert [r.window.status for r in recs] == ["watch", "act"]
