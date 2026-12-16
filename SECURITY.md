# Security and trust

Public source is intentionally readable and forkable. Official repository write access remains limited to trusted maintainers. Require PRs, forbid force pushes and deletion on official main, and do not give app generation agents administrator credentials or a bypass rule.

Application JavaScript is **untrusted executable code**. The optional human-readable preview guide and required journal are data, not evidence of code safety. The journal must never contain secrets or private information; Markdown is copied as text and must not be evaluated/rendered unsafely.

The RAITH GPU API is a programming contract, not a JavaScript security boundary. Do not load an unreviewed preview on the Store's own origin or a profile with authenticated sessions, secrets or important storage. Use a disposable separate origin/profile, install the exact trusted runtime separately only with explicit user approval, and check its integrity. Do not expose a privileged native bridge. CI never executes application code; it only assembles, hashes and syntax-checks it. Syntax checks, a checksum and a PR are not proof that code is safe.

Use GitHub-hosted unprivileged pull_request workflows, read-only permissions, no secrets, no self-hosted runners and no pull_request_target execution of proposed code. Review external workflow runs before authorization. Never grant untrusted PRs publish access; publish only reviewed artifacts from official main via a separate trusted deployment pipeline.

Native package execution, camera/microphone permissions, external networking and an in-OS Store downloader are not part of this initial format. They need a separately reviewed capability/trust model. Report suspected security issues privately to the maintainer; contact details are in the official PocketOS repository.
