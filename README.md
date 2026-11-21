# Thesis-2027-EV-PQC-Prototype
Python-based simulation of classical, post-quantum, and hybrid authentication for electric vehicle charging infrastructure.

## Project structure

- `ev.py` - Electric vehicle client model.
- `evse.py` - Electric vehicle supply equipment model.
- `server.py` - Local simulation entry point.
- `crypto.py` - Cryptographic primitives.
- `logger.py` - Shared logging configuration.
- `results_analysis.ipynb` - Experiment results notebook.
- `tests/` - Automated tests.
- `experiments/` - Reproducible experiment scripts and configurations.
- `results/` - Generated measurements and reports.
- `docs/` - Architecture and thesis documentation.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

```powershell
python server.py
pytest
```
