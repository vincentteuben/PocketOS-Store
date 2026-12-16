# App journal format

A required part of every `raith-web-v1` app is `apps/<id>/JOURNAL.md`.
Write the chapter before app acceptance, then keep it with the submitted
revision. It is part of the app's public MIT-licensed contribution.

The first line must be a level-one chapter title. Immediately follow it
with the literal notice shown below (a blank line is allowed). Write at
least one substantive paragraph of original fiction. Use basic Markdown
prose only; no URLs, embedded images, or raw HTML. UTF-8, max 32 KiB.
The builder copies the Markdown bytes and exposes a separate SHA-256;
it does not evaluate links, render HTML or execute content.

```markdown
# The title of the chapter

> Fictional office story — not a test or release report.

The office had barely recovered from yesterday's adventure when...
```

This notice remains at the start of the journal when a future release
appends a separately titled chapter. Preserve accepted episodes exactly.
Do not declare imaginary tests PASS. Factual controls, runtime, review
and test results belong in the PR and preview status, not this story.

See [CREATE.md](CREATE.md) for tone, continuity, contributor review,
privacy and publication rules.
