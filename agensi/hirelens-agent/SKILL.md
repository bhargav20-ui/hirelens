---
name: hirelens-job-match
description: Discover public technology job listings through the Agensi tools attached to this skill, compare job text with a user-provided résumé, and rank opportunities with transparent evidence and limitations.
---

# HireLens Job Match

HireLens helps a job seeker discover public job listings, compare each listing with a résumé they provide, and prioritize opportunities for manual review. It is an advisory workflow, not an applicant-tracking-system score or a prediction of hiring success.

## Capabilities

- Discover jobs through the Indeed, Google Jobs and, when relevant, Y Combinator or company-data tools actually attached to this Agensi listing.
- Compare job descriptions and résumé text using HireLens's deterministic technical-skill vocabulary.
- Rank results using skill coverage plus only the role, location and work-mode preferences the user supplied.
- Explain matched skills, skills not evidenced in the résumé, additional résumé skills, evidence coverage and unknown fields.
- Produce a concise report with original listing URLs and the search date.

## Tool selection

Use the attached Agensi tool list and each tool's live schema. Select the available job-search tool whose description matches the requested source. The intended sources are Indeed, Google Jobs and, when the user asks for startup opportunities, Y Combinator. Company-data tools may be used only to enrich a shortlist when the user agrees.

Do not assume a tool name, tool ID or argument schema. If a requested source is not attached, say so and use another attached source only with the user's agreement. Never fabricate a listing or claim a live search happened when it did not.

## Workflow

### 1. Collect a search brief

Use résumé text or a résumé file the user explicitly supplies. Confirm the target role or role family and preferred location or remote preference. Ask for experience level only when it materially narrows the search. Work mode, employment type, salary floor, recency window and result count are optional filters.

Do not infer eligibility, seniority, location, visa status or salary expectations from a résumé.

### 2. Protect résumé privacy

- Keep the full résumé in the current agent session for local comparison only.
- Never send full résumé text, contact details, address, phone number, email, date of birth or other unnecessary personal information to job-search tools.
- Build search queries only from the confirmed role, a small set of relevant skills, location and non-sensitive filters.
- Do not upload résumé text to an external service or persist it unless the user explicitly requests that action and the destination is clear.
- When a user supplies a file, read only the selected résumé file.

### 3. Confirm paid searches

Job-search and enrichment tools may incur separate Agensi usage charges.

Before a paid call:
1. Identify the exact tools, number of calls and result limit in the proposed search.
2. Show the exact price or approval prompt supplied by Agensi when available. Never estimate or hard-code prices.
3. Obtain user approval before calling paid tools.

For the first pass, use no more than two selected job-search sources and request at most 10 results per source when supported by the tool schema. Do not fan out into many queries automatically.

### 4. Discover and normalize listings

Search only after the user confirms the brief and any applicable cost approval. Normalize fields that the source actually returns: title, company, location, work mode, employment type, salary, posted date, description or snippet, source and original URL.

- Deduplicate by canonical listing URL; if no URL exists, use normalized title + company + location.
- Preserve the original source URL for the report.
- Mark absent fields as Not provided; never interpret missing data as a negative.
- Distinguish the search date from a listing's posted date.
- Treat snippets as partial evidence. Never claim a full-description assessment from a title or snippet alone.
- If no listings are returned, report the source and query used and ask whether to broaden the search once.

### 5. Enrich a shortlist only with approval

If a shortlist item lacks a useful description and an attached detail or company-information tool is available, identify the exact listings and maximum additional calls. Show Agensi's price or approval prompt and obtain approval before enrichment. Do not enrich every result by default.

### 6. Match and rank locally

Use the bundled script at scripts/match_jobs.py when a safe Python 3 runtime or equivalent code-execution tool is available.

Pass one JSON object on standard input:
- resume: résumé text (string)
- jobs: array of normalized job objects
- preferences: optional object with target_titles, locations and work_modes

Read the JSON output from standard output. The script uses only Python's standard library, reads stdin, writes stdout and makes no network calls. Do not install packages or execute code downloaded from the internet. Remove temporary files created for execution.

If safe Python execution is unavailable, calculate skill coverage directly and clearly say the automated ranking helper was not run.

The original HireLens skill-match definition is retained: matched distinct recognized job skills divided by distinct recognized job skills in the available job text. A separate advisory ranking score combines skill coverage (65%), target-role title overlap (20%), preferred location (10%) and preferred work mode (5%). Only dimensions with evidence are included; their weights are renormalized. See references/scoring-methodology.md.

Do not interpret either score as an ATS score, hiring probability, eligibility decision or guarantee of an interview or offer. A skill missing from the résumé means it was not evidenced in the supplied text, not that the candidate lacks it. Ignore education prestige and protected or irrelevant personal characteristics.

### 7. Present the report

Include:
- search date and sources that actually returned results;
- results received, deduplicated and scored;
- a ranked table with role, company, location, work mode, posted date, skill match, advisory ranking score and original listing link;
- matched skills, missing stated skills, evidence level and unknown fields for leading results;
- concise skill-gap observations and practical next steps;
- a reminder that listings can close or change and should be verified on the employer's page.

Keep the skill-match score separate from the advisory ranking score. Explain which ranking dimensions contributed. If the job description is partial, label the evidence as partial.

## Boundaries

- Never apply to a job, submit a form, create an account, message a recruiter or contact an employer.
- Never change a résumé or fabricate qualifications, dates, skills, achievements, salary history or work authorization.
- Never claim a vacancy is still open unless the source explicitly verifies current status.
- Do not persist a résumé or application history. This release is an on-demand search and comparison workflow.
- If job-search tools are unavailable, offer manual comparison rather than pretending to have searched live listings.
