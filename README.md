# ESOF401 Task Manager API

A small Flask REST API prepared for the ESOF401 Software Deployment & Maintenance project.

## Requirements
- Python 3.10+
- pip

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements-dev.txt
python app.py
```

The API runs at `http://localhost:5000`.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/tasks` | List tasks |
| POST | `/tasks` | Create a task; JSON body: `{"title":"Example"}` |
| DELETE | `/tasks/<id>` | Delete a task |

## Run tests

```bash
pytest -v
```

## Notes
This starter stores tasks in memory. Data resets when the application restarts.
Docker, CI/CD, monitoring configuration, screenshots, and the final report will be added in later project stages.
