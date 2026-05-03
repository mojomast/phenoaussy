# Phenoa

Phenoa is a local-first Python CLI that translates phenology — budburst, first insects, frost risk, growing degree days, pollen timing, leaf fall, and local microclimate cues — into household action windows.

Instead of fixed-date reminders like “clean gutters every October” or “start allergy prep April 1,” Phenoa asks what seasonal cues are happening **right here** and explains whether to watch, prepare, act, wind down, or recover.

## Install

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

## Quick demo

```bash
phenoa --data demo.json sample --today 2026-04-16
```

This prints a seasonal cue board with false-spring warnings, active pest-prep windows, and HVAC/service timing guidance.

## Commands

```bash
phenoa --data home.json init --region "upper-midwest" --climate "humid continental" --domains pollen,garden,hvac
phenoa --data home.json cue early-bud --date 2026-03-20 --note "maple buds swelling early"
phenoa --data home.json cue frost-warning --date 2026-03-24
phenoa --data home.json signal gdd 125 --date 2026-04-15
phenoa --data home.json task "Stage tender seedlings" --domain garden --phase early-bud --lead 10 --false-spring --cues early-bud --threshold 120 --recovery "use row cover or restart seedlings"
phenoa --data home.json board --today 2026-04-16
phenoa --data home.json board --today 2026-04-16 --json
phenoa --data home.json export --format csv
```

## Recommendation states

- **watch** — cue basis is missing or the prep window has not opened
- **prepare** — stage supplies or book services before the peak
- **act** — cue or thermal threshold indicates the active window
- **wind-down** — peak passed; clean, store, preserve, or follow up
- **recover** — window was missed; choose a smaller recovery action and adjust next year

Every recommendation includes a rationale and the cue basis. False-spring-sensitive tasks can be staged without being marked safe for irreversible execution.

## Data and privacy

Phenoa stores plain JSON locally. It does not require accounts, GPS, sensors, cloud sync, or external APIs. You can inspect, export, or delete the data file at any time.

## Development

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest tests/ -q
PYTHONPATH=src python3 -m phenoa --help
```

## Architecture

- `models.py` — dataclasses for contexts, cues, tasks, thermal signals, action windows, and outcome reviews
- `engine.py` — deterministic phenology rule engine and Markdown cue-board renderer
- `storage.py` — local JSON persistence and sample data
- `cli.py` — argparse command surface
