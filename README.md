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
python interview-app/run_tests.py            # every test; exits 1 if any fails
python interview-app/run_tests.py switch doc # only test_switch.py and test_doc.py
```

The tests load `interview-app/index.html` with a mocked Claude runtime. They use the first bank they find: `$BANK_JSON`, then `bank/problems.json`, then the Claude project copy, then `bank/problems.example.json`. Several tests need a real bank with a few DSA, AI and behavioral problems, so the example alone isn't enough. `interview-app/testdata/problems.test.json` is a small made-up list that passes all tests; GitHub uses it.

On every push to `main`, GitHub runs all tests (`.github/workflows/deploy-app.yml`). If they pass, the `app-tested` branch moves to that commit and Claude's hourly check in Duet publishes the app from it. If they fail, GitHub opens or updates a `test-failure` issue and nothing is published. Generated test pages go to a temp folder. See `interview-app/testenv.py` for all the options.

## Updates

This repo is the main source of truth. Every app change or bug fix is committed and pushed here first. The app is republished only from a commit where `run_tests.py` passes. Bank updates go to the local, gitignored `bank/` folder.
