# HireLens

Compare a job listing and résumé in a browser. The FastAPI backend uses a fixed vocabulary, token boundaries and common aliases. No API key or database is needed.

## Run locally

From the repository root, with Python 3.11+ in a virtual environment

```sh
cd backend
python -m pip install -r requirements.txt
python -m unittest
python -m uvicorn app.main:app --reload
```

Open [the workspace](http://127.0.0.1:8000/workspace) and select **Try an example**. The service also exposes a health endpoint at `/health`. The sample matches four of five skills (80%) and highlights Docker. Explore POST /analyze in [API docs](http://127.0.0.1:8000/docs).

## Deployment

A Render Blueprint is included in `render.yaml`. It deploys the FastAPI backend and serves the workspace from the same service.

For a manual Render Web Service:

- Runtime: Python
- Build command: `pip install -r backend/requirements.txt`
- Start command: `uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT`
- Health check: `/health`

No API key, database, or external model provider is required. The demo is stateless and does not persist submitted résumé or job-description text.

## Interpretation

The percentage is the fraction of distinct recognized job skills also mentioned in the résumé. If none are recognized, the API keeps the numeric score at zero for compatibility and returns `scorable=false`. The page shows an unavailable score.

Matching ignores seniority, negation and required versus preferred wording. Abbreviations can be ambiguous. Review results manually. The app processes text on the server without saving it to a database or sending it to a model provider. Use a trusted server and remove personal identifiers.

## Agensi agent skill

A separate, self-contained Agensi-compatible HireLens skill is maintained under `agensi/`. It adds agent instructions for live job discovery through tools attached to an Agensi listing and local résumé-to-job matching. It does not replace the existing FastAPI application.

See `agensi/README.md` for packaging and testing instructions. The skill is not uploaded or published to Agensi by this repository change.
