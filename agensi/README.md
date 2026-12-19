# HireLens Agensi skill

This directory contains a separate, self-contained agent skill package. It does not replace or modify the existing FastAPI application in backend/.

## Contents

- hirelens-agent/SKILL.md: agent instructions and tool-use workflow.
- hirelens-agent/scripts/match_jobs.py: standard-library matcher, safe to run with JSON stdin/stdout.
- hirelens-agent/references/scoring-methodology.md: score definitions and limitations.
- tests/test_match_jobs.py: unit tests.
- build_zip.py: reproducible Agensi ZIP builder.

## Build the upload ZIP

From the repository root, run:

    python agensi/build_zip.py

The ZIP is created at agensi/dist/hirelens-job-match.zip. SKILL.md is at the ZIP root; tests and the ZIP builder are excluded. Generated output in agensi/dist/ should not be committed.

## Run tests

From the repository root, run:

    python -m unittest discover -s agensi/tests -v

The matcher accepts one JSON object with resume (string), jobs (array of normalized listing objects), and optional preferences (target_titles, locations and work_modes). It writes one JSON result to stdout.

Live discovery is directed by SKILL.md through the Agensi tools attached to an eventual listing; the Python helper only performs local scoring and does not call Agensi. Tool names and schemas must be confirmed inside Creator Studio before submission. Tool calls may incur separate usage charges.

This repository change does not create an Agensi account, upload a ZIP, submit a listing or publish the skill.
