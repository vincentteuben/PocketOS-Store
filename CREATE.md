# Create: from idea to playable preview

**One idea. One proposal. One decision at a time.**

This is the host-independent interaction contract for
`Create github.com/vincentteuben/PocketOS <your original idea>`.
It is not a second application renderer or a claim that every LLM host can
execute the original RAITH runner.

## The conversation

| State | What the user sees | What happens next |
|---|---|---|
| Proposal | Eline's single visual concept, the objective, the intended controls, supported target and one Isis cost estimate | No writes or code generation yet. Ask **Build** or **Change**. |
| Authorized | “Hey ho, let's go!”, “Push to main!” or **Build** | Verify the user's own fork and create `app/<id>`; never treat this as upstream write permission. |
| Building | One brief progress update explaining what is being made, with uncertainty if blocked | Build only the approved app and its fictional office chapter. Run available checks; do not install or launch privileged code. |
| Preview | Actual preview, simple controls, explicit runtime status and one journal teaser | Ask **Accept & submit**, **Change**, or **Hold**. |
| Accepted by author | The accepted version and commit, known limitations and the journal | With explicit submission approval, open a PR from their own fork. The PR is not Store acceptance. |
| Under review | PR link and evidence/check status | Independent maintainer reviews source, capabilities, license, journal and runtime evidence; no automatic merge. |
| Listed | A maintainer merged the exact app on official main | Catalogue eligibility only; public deployment, download and native integration are separate. |

**Build approval is distinct from app acceptance and submission.** If the
user only says “I accept”, offer submission (or wait for permission).
If they explicitly say **Accept & submit** after seeing the candidate, that
authorizes submission of that revision, not its merge. A change request
reopens that draft in the same fork. Hold/reject leaves it unpublished.
Never ask them to choose ten settings before proposing a sensible default;
ask only for a missing requirement that materially changes the proposal.

## Proposal card

**Eline** — one original visual concept. Show an actual concept render if
supported by the host; otherwise use a clearly labelled text concept or
UI description, never pass it off as an actual generated image or running
app. Keep one task, one clear action, readable labels, large touch targets,
consistent spacing, predictable keyboard/touch controls and meaningful
feedback. Respect the 800×480 RGB565 supported surface; test contrast,
clipping and keyboard/touch where real execution is available.

**Isis** — one cost estimate in the user's currency. Quote the selected
provider/model, pricing source and assumptions, expected number of build
and revision attempts, and an estimated range. If provider, pricing or
usage are unknown, label the monetary value unknown. Do not invent token
balances, convert currencies without a rate, guarantee a bill, or display
AI charges as a PocketOS fee. User's LLM provider charges may apply;
PocketOS does not charge for generation or submission. Before expanding
scope or repeating an expensive generation, explain the new estimate and
ask before proceeding. No background spending.

**Example output layout** (replace placeholders with actual facts):

> **My app — visual concept**  
> [Original design concept, or explicitly labelled text concept]  
> Controls: [keys and touch actions] · Target: RAITH web v1  
> **Isis:** estimated LLM cost: [range or unknown], [assumptions].  
> **Next:** Build (“Hey ho, let's go!”) or Change.

## First playable preview

Keep the preview output small: app name/version, actual preview link or
supported execution handoff, one-line keyboard/touch controls and honest
qualification status. Point to the included `README.txt` for opening the
preview, `preview.json` for the SHA-256 and machine-readable build status,
and `JOURNAL.md` for the complete chapter. Do not imply that a static
concept, downloaded HTML, syntax check, or checksum proves execution.

Use a disposable separate origin/profile and the exact compatible
ATUM-managed RAITH runtime, provisioned only with explicit permission.
Never run untrusted app JavaScript with privileged credentials or access
to real user data. See [SECURITY.md](SECURITY.md).

### When something is unavailable

- **No GitHub write access:** keep candidate files local/downloadable;
  show that no branch or PR was created. Do not ask for admin credentials.
- **Unsupported camera, audio, filesystem, network or native request:**
  explain the current v1 drawing/input limit and propose an achievable
  alternative or wait for a qualified capability path.
- **Real runtime missing, boot error or host cannot execute HTML:**
  offer the exact generated preview file and upstream runtime guidance;
  mark **not run**, not PASS. Do not silently install, invent WASM or swap
  in Canvas or another renderer.
- **Validation error:** show the actionable error, fix the candidate
  without changing upstream infrastructure, then run checks again.
- **User rejects or pauses:** no PR, official catalogue entry or public
  story. Only publish after explicit author acceptance and independent
  maintainer approval.
- **PR blocked or rejected:** preserve the private/draft intent, report
  the reason and offer a revision or withdrawal. Never bypass rulesets.

## The PocketOS office journal

**The PocketOS Chronicles — Come for the apps. Stay for the story.**

An original app is the next episode of the fictional PocketOS company
serial. Apply the mandatory [editorial contract and checklist](JOURNAL_FORMAT.md):
character-driven scenes, ongoing story arcs, authentic voices and a
standalone payoff. Write for the pleasure of reading, not to pressure
people into spending or generating more apps. Include one `apps/<id>/JOURNAL.md` in the same fork branch, after
build authorization, and offer it with the preview. Storytelling is
part of the pleasure, not a substitute for engineering or evidence.

- Read [the established fictional team](https://github.com/vincentteuben/PocketOS/blob/main/doc/TEAM.md) (when available; otherwise use the public project team description) and a bounded sample (e.g. three) of the latest accepted Store stories in chronological official PR merge/commit order, oldest of that sample first, not alphabetical app ID. Maintain character voices, the existing setting, consequences and a thread that the next episode can continue. For simultaneous submissions that did not have access to each other, write parallel/interleaved scenes, not an invented episode sequence. Do not assign a new shared mutable index. If an earlier story or chronology is unavailable, state that rather than invent its content.
- Write a short, genuinely enjoyable chapter (roughly 500–900 words by
  default; a shorter, stronger story is welcome) with scene-setting,
  natural dialogue, absurd office humour, a small turning point or
  running gag, and an ending that invites a next episode. Do not
  produce a technical changelog disguised as a novel or repeat the
  same formula each time.
- The accepted app's functionality may inspire fiction, but declare
  the story fictional. Never claim real Git actions, builds, tests,
  user behaviour, prices, security certification or approval inside
  the fiction. Report the factual evidence **separately** in chat/PR.
- Use only fictional characters and safe public project context. No
  secrets, private conversations, real personal details, real-world
  personal accusations, or presumed user emotions. User-specific
  story material requires explicit permission; default to omitting it.
- A draft chapter stays in the app fork with the candidate; show a spoiler-free teaser
  and let the user review the full text before submission. A rejected
  app's chapter is not official canon. Only merged submissions become
  canonical; accepted chapters are not silently rewritten.
- An app update appends a new clearly titled chapter to that app's
  existing journal, preserving prior accepted text, rather than
  replacing old episodes. Fifty different forks need not share one
  writable journal file.

Use the format in [JOURNAL_FORMAT.md](JOURNAL_FORMAT.md). The builder
includes the original UTF-8 journal as a non-executable Markdown download;
a human reviewer decides whether it fits the serial. The validation
check enforces file presence, size and basic shape, not literary quality
or factual truth.
