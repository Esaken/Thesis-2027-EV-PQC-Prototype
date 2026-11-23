# Thesis-2027-EV-PQC-Prototype
Python-based learning prototype for communication between an electric vehicle (EV), charging equipment (EVSE), and a central management server.

## Project structure

- `ev.py` - Electric vehicle client; sends an EV ID and message over TCP.
- `evse.py` - Charging station; receives the EV request, asks the management server for authorization, and replies to the EV.
- `server.py` - Central management server; approves registered vehicle IDs.
- `crypto_demo.py` - Earlier local RSA signature demonstration.
- `crypto.py` - Cryptographic primitives used by the signature demonstration.
- `logger.py` - Console logging and CSV experiment records.
- `notes.ipynb` - Plain-language learning notes (Markdown cells only).
- `results_analysis.ipynb` - Placeholder for future experiment analysis.
- `results/authentication_log.csv` - Appended record of EV connection and authorization outcomes.
- `experiments/`, `docs/` - Folders for future work.
- `tests/` - Automated cryptography tests.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the communication and authorization demonstration

Open three terminals in the project folder and activate `.venv` in each.

In terminal 1, start the central management server:

```powershell
python server.py
```

In terminal 2, start the charging station:

```powershell
python evse.py
```

In terminal 3, send a request using the default registered EV ID:

```powershell
python ev.py
```

The management server currently registers `EV-001`, so it should be accepted. Try an unregistered ID:

```powershell
python ev.py EV-002
```

That request should be rejected. The EVSE logs connection attempts, decisions, and request handling time to the console. Each request is also appended to `results/authentication_log.csv` with a timestamp, EVSE ID, EV ID, decision, response time in milliseconds, and a short message. The response time measures EVSE handling from accepting the connection through checking with the management server; it does not include network transit time. The CSV accumulates rows across runs.

This is a local learning simulation: messages are readable and the services do not yet authenticate one another or encrypt their communication. Stop each server with `Ctrl+C`.

## Run the earlier RSA signature demonstration

```powershell
python crypto_demo.py
```
