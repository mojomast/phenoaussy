import json
from pathlib import Path
from phenoa.storage import Store
from phenoa.cli import main

def test_sample_store_contains_tasks(tmp_path):
    path=tmp_path/"sample.json"
    st=Store.sample(path)
    assert path.exists()
    assert len(st.tasks()) == 3
    assert len(st.cues()) >= 3

def test_cli_init_and_export_json(tmp_path, capsys):
    data=tmp_path/"home.json"
    assert main(["--data", str(data), "init", "--region", "ozarks", "--domains", "pollen,pests"]) == 0
    capsys.readouterr()
    assert main(["--data", str(data), "export"]) == 0
    out=capsys.readouterr().out
    payload=json.loads(out)
    assert payload["contexts"][0]["coarse_region"] == "ozarks"

def test_cli_add_cue_task_signal_and_board_json(tmp_path, capsys):
    data=tmp_path/"home.json"
    main(["--data", str(data), "cue", "first-mosquito", "--date", "2026-04-10"]); capsys.readouterr()
    main(["--data", str(data), "signal", "gdd", "250", "--date", "2026-04-10"]); capsys.readouterr()
    main(["--data", str(data), "task", "Mosquito prep", "--domain", "pests", "--phase", "first-mosquito", "--cues", "first-mosquito"]); capsys.readouterr()
    main(["--data", str(data), "board", "--today", "2026-04-11", "--json"])
    rows=json.loads(capsys.readouterr().out)
    assert rows[0]["task_title"] == "Mosquito prep"
    assert rows[0]["matched_cues"] == ["first-mosquito"]

def test_cli_sample_prints_false_spring(tmp_path, capsys):
    data=tmp_path/"demo.json"
    main(["--data", str(data), "sample", "--today", "2026-04-16"])
    out=capsys.readouterr().out
    assert "Phenoa Seasonal Cue Board" in out
    assert "False-spring warning" in out

def test_cli_review_records_timing_failure(tmp_path, capsys):
    data=tmp_path/"home.json"
    main(["--data", str(data), "review", "Start allergy meds", "--year", "2026", "--result", "missed prep lead time", "--adjustment", "start two weeks earlier"])
    capsys.readouterr()
    payload=json.loads(data.read_text())
    assert payload["reviews"][0]["timing_result"] == "missed prep lead time"

def test_csv_export_has_rows(tmp_path, capsys):
    data=tmp_path/"home.json"
    main(["--data", str(data), "cue", "leaf-drop", "--date", "2026-10-01"]); capsys.readouterr()
    main(["--data", str(data), "export", "--format", "csv"])
    out=capsys.readouterr().out
    assert "kind,title_or_name" in out
    assert "leaf-drop" in out
