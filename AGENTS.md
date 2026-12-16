# PocketOS Store agent instructions

Read [llms.txt](llms.txt), [CREATE.md](CREATE.md), [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) before generating, changing or publishing an application.

* Boot is read-only. Never install, modify or replace ATUM, RAITH or PocketOS during an ordinary launch.
* Create starts with Eline's one visual concept and Isis's one provider-dependent cost estimate (currency, assumptions and uncertainty). Do not produce code or mutate Git until the user approves that plan.
* Follow the one-decision-at-a-time Create state machine in CREATE.md. Show one proposed design and cost before asking permission; distinguish concept, assembly/syntax validation, actual runtime acceptance, submission and maintainer acceptance.
* Community approval ("Hey ho, let's go!", "push to main!") means build in the authenticated user's own fork and feature branch. NOT official main, and NOT approval for Store inclusion. Verify owner and branch before every write. If GitHub write access is unavailable, supply a local/downloadable candidate instead.
* Koen creates `app/<id>`; keep generated application files isolated to `apps/<id>/`. Existing app updates require an owner-authorized contribution. Do not edit the template, core, workflow or other apps as part of Create.
* Generate one original app using only the documented RAITH graphics/input API. Do not invent WASM, copy existing commercial assets, access DOM/storage/network, start independent timers, or replace the presenter. Use real supported runtime for execution; distinguish build/syntax checks from device acceptance.
* Include one original fictional office chapter in `apps/<id>/JOURNAL.md`. Read a bounded number of latest accepted chapters for continuity; follow JOURNAL_FORMAT.md, protect privacy, and report real engineering evidence separately. A draft belongs to the candidate app branch; a rejected app or unmerged PR has no official chapter. Review journal before submitting; append rather than overwrite accepted chapters on app updates.
* On user acceptance and explicit submission approval, offer/open a PR to official PocketOS-Store. Never automatically merge, self-approve, bypass protection or claim Store acceptance. A maintainer independently reviews the exact submitted revision, including source, license and runtime behavior.
* User-authored code is untrusted. Do not execute it with repository credentials, on privileged runners or in an origin/profile containing sensitive data. CI only assembles and syntax-checks previews.
* Explicit maintainer work on infrastructure is a separate, authorized workflow; follow the repository rules and report actual commits and CI state.
