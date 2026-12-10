# Deploy queue (do not merge)

This pull request stays open on purpose. On every push to `main`, the **Deploy app**
workflow posts a comment here. Claude's deploy thread watches this PR, so each
comment wakes it: it runs all app tests on `main` and republishes the Mock Interview
Room app only if they pass (on failure it opens a `test-failure` issue).
