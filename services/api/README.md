# JobPilot API (`services/api`)

FastAPI backend. **Implementation starts in Phase 2.**

Phase 0 includes the job-source adapter contract at `app/adapters/base.py`.

Planned local run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
