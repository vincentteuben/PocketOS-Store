# App journal format

A required part of every `raith-web-v1` app is `apps/<id>/JOURNAL.md`.
Write the chapter before app acceptance, then keep it with the submitted
revision. It is part of the app's public MIT-licensed contribution.

The first line must be a level-one chapter title. Immediately follow it
with the literal notice shown below (a blank line is allowed). Write at
least one substantive paragraph of original fiction. Use basic Markdown
prose only; no URLs, embedded images, or raw HTML. UTF-8, max 32 KiB.
The preview builder copies the Markdown bytes and exposes a separate SHA-256;
it does not evaluate links, render HTML or execute content. The separate
Chronicles reader escapes all contributed text and displays plain prose.

```markdown
# The title of the chapter

> Fictional office story — not a test or release report.

The office had barely recovered from yesterday's adventure when...
```

This notice remains at the start of the journal when a future release
appends a separately titled chapter using another level-one heading (`# Title`),
without repeating the notice. Leave all earlier bytes unchanged. Preserve accepted episodes exactly.
Do not declare imaginary tests PASS. Factual controls, runtime, review
and test results belong in the PR and preview status, not this story.

See [CREATE.md](CREATE.md) for tone, continuity, contributor review,
privacy and publication rules.

## The PocketOS Chronicles — editorial contract

**Come for the apps. Stay for the story.**

Vincent's intent is a continuing office comedy-drama that reads like a good
book or a favourite series, not a series of disconnected AI sprint reports.
Every authorized new app deserves an original episode, even when the app
is tiny. Make the story worth reading for someone who knows nothing about
the app or embedded software. An update can continue the serial as well.

### The world and its voices

- The established [team guide](https://github.com/vincentteuben/PocketOS/blob/main/doc/TEAM.md)
  is the character bible. Preserve personalities, relationships, the office
  setting, established quirks and consequences. Do not turn characters into
  interchangeable engineering job titles or caricatures.
- Keep dialogue idiomatic: CP, Bob and the fictional community manager Isis
  speak English; Lotti mixes Dutch and Jamaican-flavoured speech naturally;
  the other teammates normally speak Dutch; zZz uses very few words. Narration
  can follow the reader's preferred language. Respect established character
  voices rather than forcing every character to speak in every episode.
- Invite a small rotating cast. People have interests, rivalries, friendships
  and lives beyond the sprint. Give quiet characters room to surprise us.
  Vincent's founder role belongs to the fictional setting; any personal
  guest appearance or contributor-specific details require explicit consent.
- Keep PocketOS's distinctive irreverent, absurd, warm humour and reggae,
  hardstyle, hardware and office culture. Let jokes emerge from personalities
  and situations, not a quota of punchlines, stereotypes, emoji, or generic
  banter. Use running gags sparingly; let them evolve.

### Write scenes, not reports

- Open on a concrete moment: something happening in the office, a strange
  object, a conversation interrupted, or the consequences of an earlier
  scene. Show the action through details, dialogue, timing and reactions.
- Give this episode a story of its own: a small desire, obstacle, reversal
  and payoff. The new app can inspire a situation or prop, but does not have
  to be the plot. A status meeting, per-person report, feature list or recap
  of today's commits is not a chapter.
- Aim for roughly 500–900 words of purposeful prose; vary length, pace,
  viewpoint and structure when the story calls for it. Never pad to hit a
  word count. Use a memorable chapter title rather than an app version.
- End on a satisfying beat, with room for an unresolved thread, a future
  encounter or occasionally a compelling cliffhanger. Not every chapter
  needs a twist or cliffhanger. Readers should want the next episode because
  they care about these characters, not because they are pressured to create
  apps, subscribe or spend LLM credits.
- At earned milestones Eline can invite a rotating teammate to co-design an
  original crown in the story, consistent with the team guide. Do not present
  fictional awards as a real image, an accepted milestone, or validation
  evidence. Actual crown artwork follows the separate maintainer ritual.

### Continuity across independent app contributions

1. Before drafting, read the team guide and up to three recent **accepted**
   episodes in official main's historical PR/commit merge order. Read the
   actual added chapter for each merge, including appended update chapters,
   rather than sorting application IDs or repeating an old chapter. Revisit
   an older chapter only when needed to resolve a callback.
2. Keep a working note in conversation of open plot threads, character
   developments, relationships and recurring props. Choose a real thread
   to develop or deliberately open a new one; do not dump the note into
   the final journal. If the accepted history is empty or unavailable,
   start a standalone episode and do not invent any predecessor as canon.
   Development examples are not accepted episodes.
3. Before submission, recheck official main for newly accepted chapters.
   Concurrent stories can be companion scenes or different perspectives
   from the same period. Do not contradict earlier accepted events, claim
   a false chronology or assign global chapter numbers in contributor
   branches. Resolve material continuity conflicts with the author.
4. Only the exact independently accepted and merged chapter becomes canon.
   Preserve accepted chapters verbatim; new episodes append on updates.
   The reading order across apps is the official acceptance history;
   the static reader (`tools/chronicles.py`) and generated `index.json` reconstruct
   it without a shared writable story counter. Prior accepted chapters cannot
   be rewritten; delisted apps are excluded from the reader. Same-commit
   chapters are tied, with app ID as the stable display order.
5. Present a short, spoiler-free, engaging teaser and the complete chapter
   with the playable preview. Review the story alongside the app; the reader
   may request story revisions independently of app revisions.

### Editorial acceptance checklist

Before submission, check with the author and, independently, at maintainer
review:

- [ ] The episode stands on its own and leaves a credible continuation.
- [ ] It follows the established voices, canon and privacy boundaries.
- [ ] It contains an actual scene, character interaction and a payoff,
  rather than a technical summary with dialogue pasted on.
- [ ] It is original, specific and enjoyable without being repetitive.
- [ ] It is explicitly fictional and never substitutes for actual test,
  runtime, cost, release or review evidence.
- [ ] The exact chapter is included with the candidate; prior accepted
  chapters are unchanged, and the notice and format requirements hold.

Literary quality is a human/editorial condition, not something the
syntactic CI validator can guarantee.
