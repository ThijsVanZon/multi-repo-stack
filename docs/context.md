# Shared context (every connected repository)

- **Ownership.** The consumer owns its product intent, source, acceptance criteria, environments and release identity; the selected multi-repo-stack commit owns lifecycle invariants and mechanisms; the pstack commit it pins supplies engineering, verification and PR workflow. Observed Git or provider state is fact, never permission.
- **Selection.** Use one clean external checkout per selected commit for the whole task, and never copy shared files or pstack into the consumer.
- **Entry.** Rerun preflight with `--expect` after resuming or long operations. Any refusal blocks dependent work.
- **Updates** are explicit consumer changes, made by the procedures in the shared checkout's `docs/guide.md`.
- **Substance.** Commit the minimum necessary. Every committed line is a permanent liability that must justify itself through clear product or repository value. Prefer deletion, reuse and simplification over addition, and add no speculative machinery. Minimize total system liability, not line count.
- **Verification.** Keep one harness-neutral verification recipe, routed from `AGENTS.md`, rather than per-harness copies such as pstack's `.cursor/skills/verify-<app>/` or a project-local formal verification skill; pstack's create and maintain methods still apply to it.
- **Approval.** Content lands only with the approval of the person who directs the work.
- **Pre-merge review.** A PR merges only after a PASS verdict on its exact head from a separately commissioned non-author, in any harness: neither the session that wrote the change nor whoever directs and approves it. For a behavior change, the verifier confirms the tests would catch its regression, for example by reverting the change. Each new head needs its own PASS, covering what changed since the last one. The verifier records the verdict as a PR comment whose first line is `PASS <head commit>` or `FAIL <head commit>`.
- Neither a selector nor these instructions grant any push, release, provider or downstream authority.
