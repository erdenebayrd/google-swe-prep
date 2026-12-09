# bank/

This folder holds the problem bank and scrape progress. The real files are kept out of git (see `.gitignore`); only this README and `problems.example.json` are published as a template.

Expected files:

| File | What it is |
| --- | --- |
| `problems.json` | The problem bank: one JSON array, append-only, stable ids. Same shape as `problems.example.json`. |
| `state.json` | Nightly scrape progress: posts already used, deferred posts, notes. |
| `sources/` | Optional raw source compilations used by the scrape. |

To start your own bank, copy `problems.example.json` to `problems.json` and add entries.

## Entry fields

`id`, `category` (`dsa`, `ai` or `behavioral`), `company`, `source` (`leetcode` or `claude-original`), `sourceUrl`, `sourcePostId`, `reported`, `addedAt`, `title`, `prompt`, `clarifications[{q,a}]` (`q` empty for plain statements), `followUps[]`, `hints[]`, `solution` (always `null` for DSA), `testCases[{input,expected}]`, `docUrl`, and optional `interviewerNotes`, `aiType` (`bug`, `feature`, `fluency`), `starterCode`, `pasteLater`, `theme`, `lookingFor` (behavioral).

Conventions: DSA entries give hints only, never solutions, and state no input-size limits. Keep the file valid JSON; a parse error empties the app's bank.
