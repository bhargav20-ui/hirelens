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

Open [the workspace](http://127.0.0.1:8000/workspace) and select **Try an example**. The sample matches four of five skills (80%) and highlights Docker. Explore POST /analyze in [API docs](http://127.0.0.1:8000/docs).

## Interpretation

The percentage is the fraction of distinct recognized job skills also mentioned in the résumé. If none are recognized, the API keeps the numeric score at zero for compatibility and returns `scorable=false`. The page shows an unavailable score.

Matching ignores seniority, negation and required versus preferred wording. Abbreviations can be ambiguous. Review results manually. The app processes text on the server without saving it to a database or sending it to a model provider. Use a trusted server and remove personal identifiers.
