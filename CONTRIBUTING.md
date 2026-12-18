# Community app contribution guide

## Supported v1 format

`raith-web-v1` is a browser/LLM preview format, **not** a PocketOS native `.pos` package. RAITH ABI 1 (800×480 RGB565) is required; the standard preview bundles the exact runtime and boots it in RAM, without installing anything. Capability surface: drawing and keyboard/touch input only; camera, audio, filesystem and network are not provided by this format. Native or other capability requests need a separate qualified SDK path. Never advertise unsupported hardware.

Make an app in a fork: put exactly these four files in `apps/<id>/`.

* `app.json`: strict metadata, seven required fields shown below, plus three optional provenance fields. ID is lowercase namespace-like (letters, digits, hyphens, 3–64 chars) and unique. Version is numeric MAJOR.MINOR.PATCH.
* `app.js`: UTF-8 JS, up to 128 KiB, defining `const app = { frame(gpu, dt, seconds) {...} }`. Optional `init(gpu)` and `status()`. Use only the documented GPU API; `gpu.keys()` and `gpu.contacts()` for accessible input. Frame work must be bounded. No HTML, external scripts, DOM, host storage, eval, timers or network. Do not include application markers or script tags.
* `LICENSE`: MIT text with actual contributor copyright. No assets/code you do not have permission to publish.
* `JOURNAL.md`: one new original chapter of the fictional PocketOS office series, in the plain Markdown form defined by [JOURNAL_FORMAT.md](JOURNAL_FORMAT.md). Keep it with the app preview, no private details or invented test evidence; append new chapters on app updates without rewriting accepted text.

```json
{
  "id": "yourname-my-app",
  "name": "My App",
  "description": "Original application.",
  "version": "1.0.0",
  "author": "yourname",
  "license": "MIT",
  "format": "raith-web-v1",
  "place-of-birth": "NL",
  "method-of-birth": "Manual",
  "spark-creator": "your-public-alias"
}
```

The last three fields are voluntary, independently optional. For unknown or
unshared origin/method/spark, omit the key entirely (no nulls or guesses).
`place-of-birth` is the app's declared ISO 3166-1 alpha-2 country code,
not a person's citizenship or inferred location. `method-of-birth` identifies
the creation tool/method; `spark-creator` is a public name or pseudonym for
the original idea creator (may differ from author). Method and spark: 1–80
nonblank Unicode code points, no ASCII controls. Existing manifests are valid
unchanged. All other unknown/duplicate keys remain invalid.
Canonical contract: https://github.com/vincentteuben/PocketOS-Contracts/blob/5fdc23a027acb16101d76d2e4ae0c22376bbabcb/Store/README.md
(pinned schema is vendored in the Store). These fields flow into catalogue
and preview metadata; display flags from the country code, not user images.

`python tools/store.py preview apps/yourname-my-app --output preview` generates a downloadable preview bundle (self-contained index.html, legacy installed.html, first-run guide, machine-readable metadata, story-first JOURNAL.html/STORY.txt, archival journal, and all licenses); `python tools/store.py build --output dist` validates every catalogue entry. Do not commit generated `dist/` or `preview/`. Use the fixture in `examples/lab-tap-grid/` as a small reference.

## Review and inclusion

1. Follow [CREATE.md](CREATE.md). Review the plan and cost estimate before generation; review the fictional journal and test the actual candidate, where supported, before submitting.
2. Obtain explicit acceptance and submission approval. Include actual console/runtime evidence, target/browser, runtime revision, controls, source copyright/license, journal review, and known limitations in the PR. If a target has not been run, say so.
3. Maintainers check the whole diff, including workflow modifications; review app behavior in an isolated disposable environment and review the standalone fictional story for privacy, authorship, continuity, character voices and literary quality using the editorial checklist in [JOURNAL_FORMAT.md](JOURNAL_FORMAT.md). Syntax/manifest checks are not a security sandbox or device acceptance.
4. Maintainers alone merge accepted entries. No direct writes by community users to official `main`. The Store may reject malicious, misleading, infringing, untested or incompatible software.
5. To release an update, increment the version and repeat review. A maintainer can remove an unsafe listing. Catalogue digests identify previews, not signatures or malware certification.

PocketOS remains MIT. Attribution via the original [crown](https://github.com/vincentteuben/PocketOS/tree/main/license) is requested but not a license condition.
