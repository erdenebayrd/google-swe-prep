# Google SWE prep

Mock-interview practice for Google SWE (L3/L4, general software engineering, not ML) interviews.

## What's here

| Path | What it is |
| --- | --- |
| `interview-app/index.html` | **Mock Interview Room**, a single-page voice mock-interview app. It runs as a Claude artifact (it uses the Claude artifact runtime for the interviewer model, voice, dictation and per-user history). Rounds: DSA coding, AI-assisted coding (bug / feature / fluency) and Googlyness behavioral, with a shared code pad, a 45-minute clock and a Strong No Hire to Strong Hire scorecard. |
| `interview-app/test_*.py` | Playwright tests that load the page with a mocked `window.claude` runtime. |
| `bank/` | Template for the problem bank (`README.md`, `problems.example.json`). The real bank (`problems.json`, scrape `state.json`) lives here locally and is gitignored. |

## Problem bank

The app reads a JSON array of problems (DSA, AI-assisted coding, Googlyness behavioral). The real bank is not published; see [`bank/README.md`](bank/README.md) for the format and [`bank/problems.example.json`](bank/problems.example.json) for a sample entry. Problems are tagged by source: `leetcode` (reported from real interviews on LeetCode Discuss, with a link to the post) or `claude-original`.

Conventions: DSA problems give hints only, never solutions, and state no input-size limits (say your own assumption, as in a real interview). System design is out of scope.

## Running the tests

```
pip install playwright && playwright install chromium
python interview-app/test_harness.py
```

The tests read the bank from `/mnt/project-files/problem-bank/problems.json`; point them at `bank/problems.json` (or `bank/problems.example.json`) to run them from a clone.

## Updates

This repo is the main source of truth. App changes and bug fixes are committed here. Bank updates go to the local, gitignored `bank/` folder.
